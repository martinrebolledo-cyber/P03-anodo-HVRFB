# P03 — Resistencias de transporte en la ACL y la AGDL del ánodo (HVRFB)

**Estudiante:** Martín Rebolledo · **Curso:** IIQ3843 (UC, 2026) · **Supervisor:** Cristóbal Castillo

Este repositorio parte de la copia docente de `rfbmodel1D` (Barros, Huerta y Pino-Muñoz; Zenodo
10.5281/zenodo.22274872, licencia MIT). Los archivos propios del proyecto son:

| Archivo | Contenido |
| --- | --- |
| `src/anodo_1d.py` | Modelo 1D estacionario del ánodo: conducción protónica + cinética HOR en la ACL (volúmenes finitos) y difusión de H₂ en la AGDL. Incluye la referencia analítica y las pruebas de verificación. |
| `notebooks/P03_Rebolledo.ipynb` | Barridos, verificación (Tabla 1) y figuras 1–3. |
| `resultados/` | CSV y PNG generados por el notebook (no se versionan). |

## Cómo reproducir las figuras

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e . && pip install -r requirements.txt && pip install ipykernel
```

Abra `notebooks/P03_Rebolledo.ipynb` en VS Code, elija el kernel `.venv` y ejecute **Run All**
(~1 min la primera vez, por el barrido del modelo de celda; luego se reutiliza
`resultados/P03_concentrado.csv`). Se generan:

| Salida | Descripción |
| --- | --- |
| `P03_tabla1_verificacion.csv` | ∫j dz = I, flujo de H₂ = I/(2F), η_protón 1D vs fórmula, malla 50 vs 100, L_AGDL → 0 |
| `P03_fig1_perfiles.png` | η(z), j_v(z) en la ACL y c_H₂(y) en la AGDL, caso base |
| `P03_fig2_concentrado_vs_1d.png` | Pérdida anódica vs j₀/j₀,base para L_ACL = 19 y 57 µm |
| `P03_fig3_agdl.png` | Pérdida agregada por la AGDL vs saturación y corriente |

Prueba rápida del modelo 1D sin el modelo de celda: `python src/anodo_1d.py`.
