"""
anodo_1d.py — Modelo 1D estacionario del ánodo de H2 de una HVRFB (proyecto P03, IIQ3843)
==========================================================================================
Autor: Martín Rebolledo · Supervisor: Cristóbal Castillo

Resuelve, aparte del modelo de celda rfbmodel1D y a la corriente que éste entrega:

  ACL (capa catalítica), z ∈ [0, L_ACL]   (z = 0: cara AGDL, z = L_ACL: cara membrana)
      di/dz = j_v(η, c)             conservación de carga protónica  [A/m3]
      i     = σ_eff dη/dz           ley de Ohm en el ionómero (fase electrónica a potencial 0)
      i(0)  = 0,  i(L) = I          (los protones salen hacia la membrana)

  AGDL (capa difusora), y ∈ [0, L_AGDL]   (y = 0: cara ACL, y = L_AGDL: canal)
      d/dy(-D_eff dc/dy) = 0        difusión de Fick estacionaria, sin reacción
      c(L_AGDL) = c_canal           (Dirichlet en el canal)
      -D_eff dc/dy|_0 = -∫ j_v dz / (2F)   (lo que consume la ACL)

  Cinética HOR (por volumen de ACL), con c_H2 de la ACL igual a la de la interfaz AGDL/ACL:
      lineal:  j_v = A_v (c/c_ref) η,              A_v = fac · j0 n f / L_ACL
      BV:      j_v = (fac·j0/L) [ (c/c_ref) e^{αa f η} − e^{−αc f η} ]

  fac = 1 reproduce la cinética de BV_lumped (i = j0 · nFη/RT);
  fac = 2 reproduce la constante usada en update_BC_membrane_anode (j_0*2). Ver el informe.

Discretización: volúmenes finitos centrados en celda (N_ACL y N_AGDL volúmenes),
sistema no lineal resuelto con scipy.optimize.fsolve. Unidades SI en todo el módulo.
"""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import fsolve, brentq

F = 96485.33212   # C/mol
R = 8.314462618   # J/mol/K


# --------------------------------------------------------------------------------------
# Parámetros
# --------------------------------------------------------------------------------------
@dataclass
class ParamsAnodo:
    """Parámetros base (rfbmodel1D/parameters/params.py, T = 32 °C)."""
    T: float = 305.15            # K
    j0: float = 12615.0          # A/m2 (densidad de corriente de intercambio geométrica)
    fac_j0: float = 1.0          # 1: como BV_lumped · 2: como la fórmula de η_protón
    n: int = 2                   # electrones por H2
    L_acl: float = 19e-6         # m
    eps_ionomero: float = 0.2    # fracción volumétrica de ionómero en la ACL
    kappa_m: float = 5.0         # S/m, conductividad de la membrana en la cara del ánodo (de la celda)
    L_agdl: float = 171e-6       # m
    eps_agdl: float = 0.6        # porosidad de la AGDL
    s_agdl: float = 0.0          # saturación de agua líquida en la AGDL (0 = seca)
    D_H2: float = 1.055e-4       # m2/s, difusividad de H2 (params.py)
    c_canal: float = 42.0        # mol/m3, H2 en el canal
    c_ref: float = 42.0          # mol/m3, concentración de referencia de la cinética
    cinetica: str = "lineal"     # "lineal" o "bv"
    alfa_a: float = 1.0          # αa + αc = n = 2 (Fuller & Harb; C8), así BV linealizado = cinética lineal
    alfa_c: float = 1.0
    con_agdl: bool = True        # False: c_ACL = c_canal (sin resistencia de transporte)

    @property
    def f(self):
        return F / (R * self.T)

    @property
    def sigma_eff(self):
        """Conductividad protónica efectiva de la ACL (Bruggeman)."""
        return self.kappa_m * self.eps_ionomero**1.5

    @property
    def D_eff(self):
        """Difusividad efectiva de H2 en la AGDL (Bruggeman, con poros parcialmente inundados)."""
        return self.D_H2 * (self.eps_agdl * (1.0 - self.s_agdl))**1.5

    @property
    def i_lim(self):
        """Corriente límite por difusión de H2 en la AGDL [A/m2] (c_int → 0)."""
        return self.n * F * self.D_eff * self.c_canal / self.L_agdl

    @property
    def A_v(self):
        """Conductancia cinética volumétrica de la cinética lineal [A/m3/V]."""
        return self.fac_j0 * self.j0 * self.n * self.f / self.L_acl


# --------------------------------------------------------------------------------------
# Cinética
# --------------------------------------------------------------------------------------
def j_volumetrica(eta, c, p: ParamsAnodo):
    """Corriente volumétrica de la HOR [A/m3] (positiva = oxidación de H2)."""
    j0v = p.fac_j0 * p.j0 / p.L_acl                       # A/m3
    if p.cinetica == "lineal":
        return p.A_v * (c / p.c_ref) * eta
    if p.cinetica == "bv":
        return j0v * ((c / p.c_ref) * np.exp(p.alfa_a * p.f * eta) - np.exp(-p.alfa_c * p.f * eta))
    raise ValueError(f"cinética desconocida: {p.cinetica}")


# --------------------------------------------------------------------------------------
# AGDL: difusión de H2 (volúmenes finitos)
# --------------------------------------------------------------------------------------
def agdl(N_H2, p: ParamsAnodo, N=50):
    """Perfil de c_H2 en la AGDL para un flujo N_H2 [mol/m2/s] que entra a la ACL.

    Devuelve (y, c, c_int, flujo_canal): y medido desde la cara ACL (y=0) hacia el canal.
    """
    L, D = p.L_agdl, p.D_eff
    dy = L / N
    y = (np.arange(N) + 0.5) * dy
    # Matriz de -D d2c/dy2 = 0 con: flujo impuesto en y=0, Dirichlet c_canal en y=L
    A = np.zeros((N, N)); b = np.zeros(N)
    for k in range(N):
        if k > 0:
            A[k, k] -= D / dy; A[k, k-1] += D / dy           # cara izquierda (interior)
        else:
            b[k] += N_H2                                      # cara y=0: sale N_H2 hacia la ACL
        if k < N - 1:
            A[k, k] -= D / dy; A[k, k+1] += D / dy           # cara derecha (interior)
        else:
            A[k, k] -= D / (dy / 2); b[k] -= D / (dy / 2) * p.c_canal   # cara del canal
    c = np.linalg.solve(A, b)
    c_int = c[0] - N_H2 * (dy / 2) / D                       # extrapolación a la cara ACL
    flujo_canal = D * (p.c_canal - c[-1]) / (dy / 2)         # flujo que entra desde el canal
    return y, c, c_int, flujo_canal


# --------------------------------------------------------------------------------------
# ACL: conducción protónica + cinética (volúmenes finitos) acoplada a la AGDL
# --------------------------------------------------------------------------------------
def resolver_anodo(I, p: ParamsAnodo, N=50, N_agdl=50, eta0=None):
    """Resuelve el ánodo 1D a la densidad de corriente I [A/m2] (I > 0: oxidación de H2).

    Incógnitas: η en los N volúmenes de la ACL y c_int (H2 en la cara ACL/AGDL).
    Devuelve un diccionario con perfiles y pérdidas.
    """
    L, sig = p.L_acl, p.sigma_eff
    if p.con_agdl and I >= p.i_lim:
        raise ValueError(f"I = {I:.0f} A/m2 supera la corriente límite de la AGDL ({p.i_lim:.0f} A/m2)")
    dz = L / N
    z = (np.arange(N) + 0.5) * dz

    def c_acl(c_int):
        return c_int if p.con_agdl else p.c_canal

    def residuo(x):
        eta, c_int = x[:N], x[N]
        c = c_acl(c_int)
        i_caras = np.empty(N + 1)
        i_caras[0] = 0.0                                     # z = 0: no hay corriente protónica
        i_caras[1:-1] = sig * np.diff(eta) / dz              # i = σ dη/dz
        i_caras[-1] = I                                      # z = L: sale I hacia la membrana
        jv = j_volumetrica(eta, c, p)
        r_eta = (i_caras[1:] - i_caras[:-1]) - jv * dz       # balance de carga por volumen [A/m2]
        # balance de H2: lo que llega por la AGDL = lo consumido en la ACL
        N_H2 = np.sum(jv * dz) / (p.n * F)
        if p.con_agdl:
            c_int_agdl = p.c_canal - N_H2 * p.L_agdl / p.D_eff   # solución exacta de Fick 1D
            r_c = (c_int - c_int_agdl) / p.c_canal
        else:
            r_c = c_int - p.c_canal
        return np.append(r_eta / max(I, 1e-12), r_c)

    if eta0 is None:
        eta0 = np.full(N, I / (p.A_v * L))
    x0 = np.append(eta0, p.c_canal)
    x, info, ier, msg = fsolve(residuo, x0, full_output=True, xtol=1e-12)
    res_max = np.max(np.abs(residuo(x)))
    if res_max > 1e-8:                                       # se juzga por el residuo, no por ier
        raise RuntimeError(f"fsolve no convergió (residuo {res_max:.1e}): {msg}")
    eta, c_int = x[:N], x[N]
    c = c_acl(c_int)
    jv = j_volumetrica(eta, c, p)

    # Valores en las caras (extrapolación con la condición de borde de flujo)
    eta_mem = eta[-1] + I * (dz / 2) / sig                   # η en la cara de la membrana
    eta_agdl = eta[0]                                        # dη/dz = 0 en z = 0
    I_int = np.sum(jv * dz)                                  # ∫ j_v dz
    N_H2 = I_int / (p.n * F)

    # Perfil de la AGDL con su propio solver FV (verifica el flujo en el canal)
    y, c_agdl, c_int_fv, flujo_canal = agdl(N_H2, p, N=N_agdl) if p.con_agdl else (None,) * 4

    # Descomposición de la pérdida en la cara de la membrana
    eta_cin = eta_cinetico_uniforme(I, p)                    # parte cinética con reacción uniforme y c = c_ref
    eta_conc = (R * p.T / (p.n * F)) * np.log(p.c_canal / c) # sobrepotencial de concentración (Nernst)
    return dict(
        z=z, eta=eta, jv=jv, i_caras=np.concatenate(([0.0], sig * np.diff(eta) / dz, [I])),
        c_int=c_int, c_acl=c, y=y, c_agdl=c_agdl, c_int_fv=c_int_fv, flujo_canal=flujo_canal,
        eta_mem=eta_mem, eta_agdl=eta_agdl, I_int=I_int, N_H2=N_H2,
        eta_cin=eta_cin, eta_proton=eta_mem - eta_cin, eta_conc=eta_conc,
        perdida_total=eta_mem + eta_conc, p=p, I=I,
    )


def eta_cinetico_uniforme(I, p: ParamsAnodo):
    """Sobrepotencial cinético si toda la ACL reaccionara por igual (sin caída óhmica), con c = c_ref.

    Lineal: η = I / (A_v L).  BV: resuelve j0·[e^{αa f η} − e^{−αc f η}] = I.
    """
    if p.cinetica == "lineal":
        return I / (p.A_v * p.L_acl)
    j0 = p.fac_j0 * p.j0
    g = lambda e: j0 * (np.exp(p.alfa_a * p.f * e) - np.exp(-p.alfa_c * p.f * e)) - I
    return brentq(g, 0.0, 2.0)


# --------------------------------------------------------------------------------------
# Carga de Pt  <->  j0   (Dickinson & Rodríguez, JES 2024, Ec. 8: j0 = i0,sp · m_Pt · a_Pt,sp)
# --------------------------------------------------------------------------------------
M_PT_BASE = 0.4      # mg Pt/cm², electrodo comercial Pt/C (Rubio-García et al. 2020; Chen, Sun & Brandon)
J0_BASE = 12615.0    # A/m², j0 del ánodo ajustado en el modelo de celda (params.py)


def j0_desde_carga(m_pt_mg_cm2, m_base=M_PT_BASE, j0_base=J0_BASE):
    """j0 geométrico [A/m²] para una carga de Pt [mg/cm²], con dispersión (a_Pt,sp) constante: j0 ∝ m_Pt."""
    return j0_base * np.asarray(m_pt_mg_cm2) / m_base


def carga_desde_j0(j0, m_base=M_PT_BASE, j0_base=J0_BASE):
    """Inversa de j0_desde_carga: carga de Pt [mg/cm²]."""
    return m_base * np.asarray(j0) / j0_base


def area_especifica_pt(f_pt):
    """Área específica de Pt [m²/g] para Pt/C con fracción másica f_pt (ajuste cúbico, Dickinson & Rodríguez 2024)."""
    return 159.5 - 201.53 * f_pt - 158.57 * f_pt**2 + 227.79 * f_pt**3


def j0_dickinson(m_pt_mg_cm2, f_pt=0.4, i0_sp=10.0):
    """Estimación independiente de j0 [A/m²] = i0,sp [A/m² Pt] · m_Pt [g/m²] · a_Pt,sp [m²/g] (chequeo de orden de magnitud)."""
    return i0_sp * (np.asarray(m_pt_mg_cm2) * 10.0) * area_especifica_pt(f_pt)


# --------------------------------------------------------------------------------------
# Referencia analítica (copia de la fórmula de update_BC_membrane_anode)
# --------------------------------------------------------------------------------------
def eta_proton_analitico(I, p: ParamsAnodo):
    """η_protón de electrodo poroso con cinética lineal: I/(σ c)[coth(cL) − 1/(cL)], c² = A_v/σ."""
    cc = np.sqrt(p.A_v / p.sigma_eff)
    cL = cc * p.L_acl
    return I / (p.sigma_eff * cc) * (1 / np.tanh(cL) - 1 / cL)


def eta_analitico(z, I, p: ParamsAnodo):
    """Perfil analítico η(z) = I cosh(cz) / (σ c sinh(cL)) (cinética lineal, c_H2 uniforme = c_ref)."""
    cc = np.sqrt(p.A_v / p.sigma_eff)
    return I * np.cosh(cc * z) / (p.sigma_eff * cc * np.sinh(cc * p.L_acl))


# --------------------------------------------------------------------------------------
# Verificación (Tabla 1)
# --------------------------------------------------------------------------------------
def verificar(I, p: ParamsAnodo, N=50):
    """Devuelve las pruebas de la Tabla 1 como lista de (prueba, valor, referencia, error %)."""
    from dataclasses import replace
    s = resolver_anodo(I, p, N=N)
    filas = [("∫ j dz vs I [A/m2]", s["I_int"], I)]
    if p.con_agdl:
        filas.append(("Flujo H2 en el canal vs I/(2F) [mol/m2/s]", s["flujo_canal"], I / (2 * F)))
    # Límite analítico: cinética lineal, c uniforme = c_ref, misma A_v que la fórmula
    pa = replace(p, cinetica="lineal", con_agdl=False, c_ref=p.c_canal)
    sa = resolver_anodo(I, pa, N=N)
    filas.append(("η_protón 1D vs fórmula [mV]", sa["eta_proton"] * 1e3, eta_proton_analitico(I, pa) * 1e3))
    s100 = resolver_anodo(I, p, N=2 * N)
    filas.append((f"η(L) malla {N} vs {2*N} [mV]", s["eta_mem"] * 1e3, s100["eta_mem"] * 1e3))
    pL = replace(p, L_agdl=1e-9)
    filas.append(("L_AGDL → 0: c_int vs c_canal [mol/m3]", resolver_anodo(I, pL, N=N)["c_int"], p.c_canal))
    return [(n, v, r, abs(v - r) / abs(r) * 100) for n, v, r in filas]


if __name__ == "__main__":
    p = ParamsAnodo(fac_j0=2.0)
    for fila in verificar(500.0, p):
        print(f"{fila[0]:45s} {fila[1]:12.6g}  ref {fila[2]:12.6g}  error {fila[3]:.2e} %")
