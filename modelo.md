# Modelo del ánodo en 1D de celda HVRFB

En este documento se desglosan todos los supuestos, ecuaciones teóricas y parámetros con los que se construyó este modelo.

## 1. Modelo físico

### 1.1 Sistema

La celda híbrida de hidrógeno y vanadio o HVRFB tiene a ambas especies coexistiendo en su estructura. En el cátodo, existe el par de especies químicas $\mathrm{VO_2^+}/\mathrm{VO^{2+}}$ en solución, el cual está separado del ánodo mediante una membrana de Nafion. En el ánodo, se encuentra el $\mathrm{H_2}$ en estado gaseoso, cuya reacción puede ser de oxidación (HOR) o reducción (HER) según la configuración de descarga o carga, respectivamente (Rubio-Garcia et al., 2020).

El sistema se enfoca, en particular, en la configuración de descarga en el ánodo de la HVRFB. Por ello, la reacción clave del modelo es la oxidación de hidrógeno (HOR) cuya $E^\circ = 0$ V vs SHE (Fuller & Harb, 2018):

$$\mathrm{H_2 \rightarrow 2H^+ + 2e^-}$$

Esta reacción ocurre gracias al catalizador de platino soportado en carbono (Pt/C) y el ionómero de Nafion. El primero tiene la función de catalizar la oxidación del hidrógeno, separándolo en protones y electrones. Estos últimos son desviados al circuito externo gracias a la conductividad del soporte de carbono, mientras que los protones son enviados hacia el cátodo a través del ionómero y el transporte en la membrana. Además, existe otro fenómeno resistivo en el ánodo producto de una capa difusora entre el ingreso de gas desde el canal y el catalizador (Dickinson & Rodríguez, 2024).

De esta manera, el ánodo se puede descomponer en cuatro bloques que ilustran el viaje del hidrógeno y los protones:

1. Canal: Alimentación de $\mathrm{H_2}$ gaseoso con una concentración de 42 mol/m$^3$ (Barros et al., 2026a).
2. Capa difusora (AGDL): Compuesta de fibras de carbono conductoras de electrones y porosas con $\epsilon_{AGDL} = 0{,}6$ y un espesor de 171 µm que distribuye el hidrógeno gaseoso en forma homogénea por todo el espacio transversal del ánodo hacia el catalizador o capa catalítica (Barros et al., 2026a).
3. Capa catalítica (ACL): Es el corazón del ánodo donde ocurre la oxidación gracias al catalizador soportado de platino sobre carbono (Pt/C) combinado con el ionómero con su fracción volumétrica de $\epsilon_{io}=0{,}2$. Tiene un espesor de 19 µm. El carbono del soporte conduce electrones y el ionómero los protones. Su porosidad es de $\epsilon_{ACL} = 0{,}4$ (Barros et al., 2026a).
4. Membrana: Compuesta de Nafion, es conductora de protones y hace de puente para estos desde el ánodo hacia el cátodo con conductividad $\kappa_{m} \approx 5$ S/m (Barros et al., 2026a) en la cara del ánodo, pero depende de la hidratación (Barros et al., 2026b).

Todos los parámetros dimensionales relativos al espesor y porosidad vienen del archivo [`rfbmodel1D/parameters/params.py`](rfbmodel1D/parameters/params.py) del modelo `rfbmodel1D` (Barros et al., 2026a), mientras que la conductividad de la membrana viene de la simulación de celda completa (caso base, sección 1 de `notebooks/P03_Rebolledo.ipynb`). 

Luego, habiendo entendido la estructura, el modelo considera su dominio en una sola dimensión que ilustra la trayectoria 1D del hidrógeno a través del espesor de las capas. Así, se definen dos variables clave:

1. Variable $z$: Recorre ACL. Toma el valor $z = 0$ en la interfase AGDL/ACL, y toma el valor de $z = L_{ACL}$ al final de la ACL, cuando empieza la membrana.
2. Variable $y$: Recorre la AGDL desde la ACL hasta el canal de donde ingresa el hidrógeno. Entonces, $y=0$ en la ACL e $y=L_{AGDL}$ en el canal.

En cuanto a los bordes del sistema (Barros et al., 2026b):

1. El canal tiene concentración fija de hidrógeno por el suministro constante.
2. Por la membrana sale toda la corriente iónica (protónica) $I$ de 500 A/m$^2$ en el modo descarga. 
3. En $z=0$ esta corriente es nula porque no entran protones a la AGDL. 
4. La corriente electrónica sale hacia el circuito por el carbono. 

Así, el modelo considera estas condiciones de borde y un estado de operación con SoC = 0,75 en el cátodo y una temperatura constante de 32°C (Barros et al., 2026b).

### 1.2 Fenómenos considerados y excluidos

En esta sección se definen todos los fenómenos relacionados a pérdidas de potencial (sobrepotenciales) que influyen en este modelo y cuáles otros fenómenos presentes en una batería se excluyen. Como toda batería electroquímica, dentro de ella ocurren una serie de obstáculos que generan pérdidas energéticas. Estas pérdidas se cuantifican como disminuciones de voltaje o sobrepotenciales. 

En el modelo 1D del ánodo, los sobrepotenciales de interés son (Fuller & Harb, 2018):

1. Sobrepotencial cinético de activación de HOR sobre el Pt en la ACL, $\eta_{act}$: Es el costo de activar la reacción. Depende de la densidad de corriente de intercambio $j_0$, que depende de la carga de Pt en el catalizador.
2. Sobrepotencial de conducción protónica a través del ionómero en la ACL, $\eta_{proton}$: Es el voltaje perdido por la distancia que deben recorrer los protones desde donde reaccionan hasta la membrana por migración. Corresponde a una pérdida óhmica que aumenta con el espesor de la ACL, y disminuye cuando aumenta $\kappa_{eff}$.
3. Sobrepotencial de concentración por difusión gaseosa de hidrógeno en la AGDL, $\eta_{conc}$: Viene del desarrollo de un gradiente de concentración necesario para la difusión continua del gas. Por ello, la concentración en la ACL es menor que en el canal, lo que disminuye la velocidad de reacción.

Los fenómenos que no se consideran en este modelo son:

1. Transporte de agua: Lo resuelve rfbmodel1D. Este modelo toma el resultado y lo usa como parámetro s y $\kappa_m$ (Barros et al., 2026a, 2026b).
2. Crossover de hidrógeno y vanadio: Algunas especies que cruzan la membrana pueden envenenar el Pt. Se asume que no afecta a la pérdida de voltaje a corto plazo y en estado estacionario. Es relevante considerarlo en la degradación del catalizador y eficiencia de la batería en un proyecto futuro (Rubio-Garcia et al., 2020).
3. Efectos térmicos sobre el desempeño: La celda se modela y opera a una temperatura que se asume constante y estable en 32°C. Como las capas del ánodo son muy delgadas (orden micrométrico), se desprecian gradientes de temperatura (Barros et al., 2026b).
4. Transporte por convección en la AGDL: El gas se mueve por difusión en la capa difusora. El flujo convectivo es en el canal, no a través del espesor de la AGDL. Además, el modelo base considera transporte sólo por difusión en `anode_residual`, por lo que el supuesto es consistente (Barros et al., 2026a).
5. Resistencia electrónica del carbono: El carbono conduce electrones mucho mejor de lo que el ionómero conduce protones, por lo que se asume $\sigma \gg \kappa$ (donde $\sigma$ es la conductividad electrónica del carbono y $\kappa$ la protónica del ionómero), entonces la caída de potencial que genera este transporte es despreciable en comparación a la del transporte de protones (Dickinson & Rodríguez, 2024).
6. Cinética HER del ánodo (modo carga): El modelo se enfoca en la descarga. El modo carga utiliza una cinética de Butler-Volmer en la que domina la rama catódica, por lo que su formulación es similar y puede quedar para un proyecto futuro.

Por lo tanto, el sistema modela el transporte 1D por difusión, conducción iónica y cinética HOR en el ánodo en modo descarga de la batería.

### 1.3 Supuestos

Los supuestos del modelo se resumen en la siguiente tabla:

| Supuesto | Justificación | Fuente |
|---|---|---|
|Estado estacionario | El ánodo responde en tiempos mucho más cortos que la celda completa|IIQ3843 (2026)|
|Modelo 1D | Se compara el espesor del ánodo (µm) con el largo de celda completa (cm), ya que el primero es mucho menor que el segundo | Barros et al. (2026a)|
|Modelo isotérmico | Espesor micrométrico |Barros et al. (2026b)|
|Conducción electrónica muy alta ($\sigma \gg \kappa$)|El sobrepotencial del carbono es despreciable| Dickinson & Rodríguez (2024)|
|Relación de Bruggeman $\kappa_{eff} = \kappa_m \epsilon_{io}^{1{,}5}$ |Corrección por porosidad y tortuosidad |Fuller & Harb (2018)|
|Difusividad efectiva $D_{eff}=D_{H_2}[\epsilon_{AGDL} (1-s)]^{1{,}5}$| Correlación de Bruggeman y s del resultado de modelo base: efecto de los poros inundados |Barros et al. (2026a) y Fuller & Harb (2018)|
|Cinética de Butler-Volmer y forma lineal |Se transfieren 2 electrones ($\alpha_a + \alpha_c = n =2$). La forma lineal es válida para $\eta<10$ mV porque $RT/F \approx 26$ mV que es mucho mayor a $\eta$ a la temperatura de la celda |Fuller & Harb (2018)|
|Primer orden en $c_{H_2}$, con $c_{H_2}$ uniforme en ACL |La ACL es mucho más delgada que la AGDL | Simplificación propia |
|$j_0 \propto m_{Pt}$ con $i_{0,sp}$ y $a_{Pt}$ constantes al cambiar la carga|Ecuación 8 de Dickinson & Rodríguez (2024) muestra a través de $j_0 = i_{0,sp} \cdot m_{Pt} \cdot a_{Pt}$ que si estos se mantienen constantes, entonces $j_0$ escala linealmente con la carga de Pt|Dickinson & Rodríguez (2024)|
|$j_0=12615$ A/m$^2$ de `params.py` corresponde a 0,4 mg Pt/cm$^2$|Los 0,4 mg Pt/cm$^2$ es la carga comercial estándar en electrodos de hidrógeno de HVRFB|Rubio-Garcia et al. (2020) y Sun et al. (2026)|
|$\kappa_m$ y s se toman de la simulación de celda completa |Permite el acople con `rfbmodel1D`|Barros et al. (2026a)|

## 2. Esquema físico

![Esquema 1D del ánodo de H₂ de la HVRFB en modo descarga](figures/esquema_anodo.png)

*Figura 1:* Corte transversal del modelo del ánodo de HVRFB con condiciones de borde y sobrepotenciales.

En el esquema se observa el camino que sigue el hidrógeno, desde que ingresa en el canal, atraviesa la capa difusora y llega a la capa catalítica, paso que cuesta un $\eta_{conc}$. En esta, se oxida en la reacción catalítica con Pt, que tiene un costo de voltaje de $\eta_{act}$. Los electrones producidos viajan por el carbono de la ACL hasta el de la AGDL, que está conectada con el circuito externo, mientras que los protones se mueven por migración a través del ionómero hasta la membrana, paso que genera una pérdida $\eta_{proton}$. 

También se observan los dominios de $z$ en la ACL y de $y$ en la AGDL. Se ven las condiciones de borde como el valor de $i=0$  A/m² en $z=0$ y de $I = 500$ A/m² en $z=L_{ACL}$ y la concentración del canal de 42 mol/m³. Por último, en naranjo se ilustra el perfil de la reacción, de modo que en una zona de 3 µm junto a la membrana es donde esta se concentra.

Cabe mencionar que tanto en el esquema como en el modelo se omiten los balances de energía y momentum. El de energía porque el modelo es isotérmico, y el de momentum porque el transporte es sólo por difusión, sin convección. Sólo se resuelven los balances de masa de hidrógeno y los balances de carga (relativo a los protones).

## 3. Modelo matemático





## Referencias

- Barros, J., Huerta Pérez, F. A. L., & Pino-Muñoz, C. A. (2026a). *rfbmodel-1D* (v1) [Software]. Zenodo. https://doi.org/10.5281/zenodo.22274872
- Barros, J., Huerta, F., & Pino-Muñoz, C. A. (2026b). *Dynamic water transport and the impact of membrane structural changes in H₂-X flow batteries* [Manuscrito].
- Dickinson, E. J. F., & Rodríguez, O. (2024). Review—Modelling catalyst layer performance in device-scale polymer electrolyte membrane fuel cell simulation. *Journal of The Electrochemical Society, 171*(6), 064507. https://doi.org/10.1149/1945-7111/ad5408
- Fuller, T. F., & Harb, J. N. (2018). *Electrochemical Engineering*. John Wiley & Sons.
- IIQ3843. (2026). *P03 — Resistencias de transporte en la AGDL y la ACL del ánodo (versión 2, reducida)* [Guía de proyecto]. Pontificia Universidad Católica de Chile. Archivo `docs/proyectos/P03_anodo.md` del repositorio del curso.
- Rubio-Garcia, J., Cui, J., Parra-Puerto, A., & Kucernak, A. (2020). Hydrogen/vanadium hybrid redox flow battery with enhanced electrolyte concentration. *Energy Storage Materials, 31*, 1–10. https://doi.org/10.1016/j.ensm.2020.05.031
- Sun, Y., Brandon, N., Weiss, D., & Kucernak, A. (2026). The importance of non-ideality of protons and water in the open circuit potential modelling of redox flow battery aqueous electrolytes. *Journal of Power Sources, 661*, 238590. https://doi.org/10.1016/j.jpowsour.2025.238590