# Ánodo de H₂ de una HVRFB: Modelo 1D, pérdida anódica y efecto de la carga de Pt

**Autor:** Martín Rebolledo · **Supervisor:** Cristóbal Castillo · IIQ3843, UC, 2026

## Resumen

En este proyecto, se desarrolla un modelo 1D del ánodo de una HVRFB usando como base el modelo concentrado de `rfbmodel1D`. En este, se resolvió la cinética HOR en modo descarga de la celda usando volúmenes finitos y acoplando la AGDL y ACL, hallando el perfil que muestra cómo se distribuye la reacción en la ACL.
De este modelo, se obtuvo que la reacción se concentra junto a la membrana bajo las cargas estándar de platino, y que al reducirla hasta 0,04 mg/cm², la reacción se distribuye mejor por la ACL y se sacrifica tan solo un 1% del voltaje total de la celda. Además, se descubrió una inconsistencia en el modelo caso base relativa al factor $2j_0$, el cual es una fuente de error a corregir. 

![Pérdida del ánodo frente a la carga de Pt](figures/P03_fig4_principal_carga_pt.png)

*Figura 4:* Pérdida de potencial anódico frente a distintas cargas de Pt.

## 1. La tecnología y su impacto en la transición energética

La energía solar y eólica son las fuentes limpias y renovables de mayor protagonismo en el país, concentrando un 48,4% de la capacidad instalada a agosto de 2026 (ACERA, 2026), pero aportan solo un 34,2% de la generación real entre julio y septiembre de 2026 (CEN, 2026). Esto ocurre porque estas fuentes no están disponibles siempre, y como parte de los excedentes diurnos se recortan y el consumo continúa en las horas nocturnas, es necesario un sistema de almacenamiento de larga duración.

Entre las tecnologías de almacenamiento, las baterías de flujo redox de vanadio (VRFB) son una opción viable debido a que logran separar potencia y energía, tienen madurez tecnológica, buen escalamiento y larga vida útil (Rubio-Garcia et al., 2020, p. 1; Aluko & Knight, 2023). Sin embargo, presentan dos problemas clave:

1. Tienen baja densidad energética, de ~22 Wh/L (Kear et al., 2012; Rubio-Garcia et al., 2020).
2. Su costo de capital se compone, en gran parte, del precio elevado del electrolito y el stack (Aluko & Knight, 2023).

Ante esta situación, la alternativa más tentadora son las celdas híbridas de hidrógeno-vanadio (HVRFB). En estas, se reemplaza el anolito por un electrodo de $H_2$ gaseoso, lo que trae varias consecuencias clave (Rubio-Garcia et al., 2020):

- Al reducir el electrolito costoso, se reduce también el costo de la inversión.
- Se compacta el sistema. El volumen que requiere el ánodo es menor al anterior y con mayor densidad energética de hasta 32 Wh/L.
- Se facilita la separación de fases, lo cual permite manejar mejor el crossover.

No obstante, las celdas híbridas requieren un catalizador de Pt soportado en carbono (Pt/C) en el ánodo. La presencia de este no es omitible ya que es el que permite que ocurra la reacción HOR/HER. Los electrodos comerciales llevan una carga estándar de 0,4 mg Pt/cm² (Rubio-Garcia et al., 2020; Sun et al., 2026). El platino es un metal escaso, de un costo considerable y oferta concentrada (U.S. Geological Survey, 2026). Por ello, aun cuando su costo en la HVRFB es menor al del vanadio, se prueban ánodos con cargas bajas de hasta 0,03 mg/cm² (Rubio-Garcia et al., 2020). Entonces, lo que busca este proyecto es cuantificar cuánto le cuesta al desempeño de la batería (en términos de caída de voltaje) bajar la carga de platino.

## 2. Brecha

El proyecto busca cuantificar cómo cambian las pérdidas del ánodo con la carga de platino, por lo que este debe ocupar esta última como la variable y que capture cómo se distribuye la reacción en la ACL. 

El modelo base es útil como punto de inicio, pero no basta para el objetivo del proyecto por cuatro puntos clave (Barros et al., 2026a; ver `modelo.md`):

1. Es concentrado: Ignora la variación espacial al tratar ACL como un solo volumen de control. No se puede visualizar el perfil de la reacción.
2. La cinética no acopla el transporte de hidrógeno por la AGDL con la reacción, ignorando $c_{H_2}$.
3. Es inconsistente internamente: Usa $j_0$ en el cálculo de $\eta_{act}$ en `BV_lumped`, pero $2j_0$ en $\eta_{proton}$ en `update_BC_membrane_anode`.
4. Usa $j_0$ como proxy de la carga de platino. No tiene la carga como un parámetro ni la relaciona con $j_0$ (Dickinson & Rodríguez, 2024).

Por otro lado, al bajar la carga de platino, no solo aumenta la pérdida $\eta_{act}$, sino que también cambia el perfil de la reacción a lo largo de la ACL, lo cual se corrobora con el valor de $\nu$ (Fuller & Harb, 2018). El modelo concentrado no puede describir este fenómeno, por lo que su error se difícil de predecir con la carga de platino y no es confiable en todo el rango.

Así, el modelo 1D busca cerrar esta brecha al evaluar el comportamiento del ánodo en 1D, acoplando la cinética de la ACL con la difusión de la AGDL con $j_0$ como una función de $m_{Pt}$.

## 3. Modificación del código

El modelo base, es decir, el código `rfbmodel1D` no se modificó, sino que se construyó un código aparte que usa los resultados del código base. Así, ambos casos se pueden reproducir y comparar.

El flujo de trabajo, entonces, fue el siguiente:

1. Se ejecutó `rfbmodel1D`, simulando la celda con I = 500 A/m² y SoC = 0,75 para 5 valores de $j_0$ y dos espesores de ACL, obteniendo los valores que se usarán después de $\kappa_m$, $s$ y las pérdidas del modelo concentrado, lo que funcionará como caso base.
2. Se creó el nuevo archivo [`src/anodo_1d.py`](src/anodo_1d.py) que toma $\kappa_m$ y $s$ y resuelve el modelo 1D por volúmenes finitos y acoplando ACL y AGDL. En este, se usa el solver, se hace la conversión entre carga de Pt y $j_0$ y se define la verificación del modelo 1D.
3. Se creó el notebook [`notebooks/P03_Rebolledo.ipynb`](notebooks/P03_Rebolledo.ipynb), el cual hace el barrido de las cargas de Pt, compara el modelo 1D con el caso base, se verifica y genera las tablas y figuras de los resultados.

También se añadieron a la carpeta `figures` el esquema del ánodo 1D y las figuras 1 a 4 del notebook, y se creó [modelo.md](modelo.md) en el cual se explica la física, supuestos y métodos que hay detrás del modelo.

El archivo `anodo_1d.py` tiene las siguientes funciones principales:

- `ParamsAnodo`: Ordena y agrupa los parámetros, con los valores que vienen de `params.py` por defecto.
- `resolver_anodo`: Función más importante, que resuelve el ánodo en 1D y entrega los perfiles y pérdidas de potencial.
- `j_volumetrica`: Describe la cinética en forma lineal o Butler-Volmer.
- `j0_desde_carga`: Convierte $m_{Pt}$ en $j_0$.
- `verificar`: Función que corre los 5 tests de la Tabla 1 del notebook para verificar el modelo 1D.

El modelo 1D aporta tres mejoras al modelo base, lo que le permite cerrar la brecha. Estas son:

1. Resuelve espacialmente la ACL: Permite obtener el perfil de $\eta(z)$ y $j_v(z)$ en vez de un valor como el modelo concentrado.
2. Acopla la cinética con la AGDL mediante el perfil de $c_{H_2}$.
3. Agrega la carga de platino $m_{Pt}$ como una variable para calcular $j_0$ y lo ingresa al resto del modelo.

Además, la verificación usa el parámetro `fac_j0`, que permite usar $j_0$ o $2j_0$ para reproducir cualquiera de las dos en el modelo base y comparar ambas con el modelo 1D. En la sección 6 se detalla cómo reproducir el código.

## 4. Resultados y análisis: caso base frente a caso nuevo


### 4.1 Pérdida del ánodo frente a la carga de Pt

| $m_{Pt}$ [mg/cm²] | $j_0$ [A/m²] | Concentrado [mV] | 1D lineal [mV] | 1D BV [mV] | Dif. 1D BV vs concentrado | Pérdida 1D BV / $V_{celda}$ | Aumento vs 0,4 mg/cm² [mV] |
|---|---|---|---|---|---|---|---|
| 0,4 | 12 615 | 2,62 | 3,34 | 3,34 | +27,6 % | 0,30 % | 0 |
| 0,2 | 6 308 | 3,85 | 4,72 | 4,71 | +22,4 % | 0,42 % | 1,4 |
| 0,1 | 3 154 | 5,75 | 6,69 | 6,67 | +16,0 % | 0,59 % | 3,3 |
| 0,04 | 1 262 | 10,10 | 10,92 | 10,83 | +7,2 % | 0,96 % | 7,5 |
| 0,01 | 315 | 27,13 | 27,51 | 25,56 | −5,8 % | 2,27 % | 22,2 |
| 0,004 | 126 | 58,85 | 59,04 | 44,30 | −24,7 % | 3,94 % | 41,0 |

En la tabla se muestran los resultados principales del modelo 1D. Se usó el estado operativo de la celda, con I = 500 A/m², $L_{ACL}$ = 19 µm y $V_{celda}$ = 1,125 V. La columna de pérdida es la suma de los sobrepotenciales: $\eta_{conc}+\eta_{proton}+\eta_{act}$. Esto se ilustra también en la Figura 4 en escalas logarítmicas, donde la caída del ánodo crece al disminuir la carga. La simulación de celda completa cae sobre la curva del modelo concentrado, lo que confirma la reproducción correcta del código.

De este resultado, se ve que al disminuir la carga a la cuarta parte, de 0,4 a 0,1 mg/cm², el voltaje perdido aumenta tan solo 3,3 mV, y la pérdida total representa un 0,6% del voltaje de toda la celda. Si la carga baja a la décima parte (0,04 mg/cm²), la pérdida sube 7,5 mV, un 1% del voltaje total. Por último, bajar a 0,004 mg/cm² (100 veces menos), la pérdida sube 41 mV, que es un 4% del voltaje de la batería. 

En Rubio-Garcia et al. (2020) demostraron que los electrodos funcionan con una carga de 0,03 mg/cm². El modelo 1D predijo que la pérdida queda acotada entre 10,8 y 25,6 mV bajo esta condición. Así, se puede afirmar que el costo de disminuir la carga de Pt a 0,04 mg/cm², es una pérdida menor, del 1% del voltaje total de la celda.

### 4.2 Carga estándar (0,4 mg/cm²) y el efecto de la inconsistencia 2·j₀

Con la carga estándar de 0,4 mg/cm², el modelo 1D calcula una pérdida mayor de 3,34 mV, mientras que el caso base de 2,62 mV, es decir, una diferencia del 27,6%. Si se separan las pérdidas de la ACL, $\eta_{act}=$ 0,52 mV es igual en ambos modelos, por lo que la diferencia está en $\eta_{proton}$, siendo de 2,81 mV en 1D y de 2,1 mV en el caso base. La comparación se resumen en la tabla adjunta (en las condiciones I = 500 A/m², $L_{ACL}$ = 19 µm):

| Modelo | $\eta_{act}$ [mV] | $\eta_{proton}$ [mV] | Total [mV] |
|---|---|---|---|
| Concentrado (caso base) | 0,52 | 2,10 | 2,62 |
| 1D con $j_0$ (consistente) | 0,52 | 2,81 | 3,34 |
| 1D con $2j_0$ (como el caso base) | 0,26 | 2,10 | 2,36 |

Para rastrear el origen de esta diferencia, se resuelve el modelo 1D con $j_0$ y con $2j_0$, y en el segundo caso, el $\eta_{proton}$ coincide con el caso base, es decir, la diferencia no viene de que el modelo 1D resuelva el perfil espacial, sino del factor $2j_0$. Este factor supone una reacción que progresa más rápido, lo que subestima $\eta_{proton}$ en aproximadamente un 25%.

Este error es, en términos relativos, un 27,6%, pero en términos absolutos, 0,7 mV (un 0,06% del voltaje de celda). Con la carga estándar, el desempeño de la batería cambia muy poco. Entonces, lo importante es que esto es un error sistemático del modelo base que, como se verá en la sección 4.4, se hace más grande a medida que crece el espesor de la ACL.

### 4.3 Cargas bajas de Pt: cambio de perfil y límite de la cinética lineal

De los resultados de la simulación se obtiene que al bajar la carga de Pt unas cien veces, $\eta_{act}$ crece unas cien veces, pasando de 0,52 mV a 52 mV. Esta relación se cumple debido a que $\eta_{act} \propto 1/m_{Pt}$. La pérdida de conducción protónica crece poco, por lo que se concluye que con poco metal, la pérdida es mayoritariamente cinética.

Por otro lado, al disminuir la carga a su centésima parte, $\nu$ baja de 6,4 a 0,64. Esto quiere decir que la reacción pasa de concentrarse junto a la membrana a repartirse uniformemente por toda la ACL. Cuando la reacción es uniforme, un solo volumen de control caracteriza bien la ACL, por eso, a bajas cargas de Pt, el modelo concentrado y el 1D lineal dan resultados similares, presentando pérdidas de 58,85 mV y 59,04 mV, respectivamente.

Sin embargo, cuando $\eta_{act}> 10$ mV, lo que ocurre bajo 0,02 mg/cm² (zona gris de la Figura 4), la forma lineal ya no es válida. El resultado lineal en 0,004 mg/cm² es una pérdida de 59,04 mV, mientras que la cinética de Butler-Volmer completa (que sí es válida), entrega una pérdida de 44,3 mV. Entonces, la cinética lineal sobrestima la pérdida en 15 mV aproximadamente. El caso base también usa cinética lineal, por lo que igual sobrestima las pérdidas.

De todo este análisis, se puede extraer que el error del caso base cambia su fuente según la carga de Pt. Con cargas altas, el error aparece por el factor $2j_0$ en $\eta_{proton}$, y a cargas bajas, el error viene de linealizar la cinética. Esto explica que el error cambie de signo en la tabla de la sección 4.1, y no es concluyente para comparar cargas.


### 4.4 Efecto de la AGDL y del espesor de la ACL

![Transporte de H₂ en la AGDL](figures/P03_fig3_agdl.png)

*Figura 3:* Transporte de hidrógeno gaseoso en la AGDL a distintas corrientes.

A partir de la figura, se puede observar el efecto de la difusión de hidrógeno por la AGDL en función de la corriente. Con la saturación del modelo base ($s\approx$ 0,12), $c_{int}/c_{canal} \approx 1$ y la AGDL agrega sólo 0,004 mV de pérdida para una corriente de celda de 500 A/m², es decir, es despreciable. Esta pérdida sólo sube si la AGDL se encuentra inundada ($s>$ 0,9), como se observa en la figura. La conclusión de esto es que el transporte en la AGDL no limita el desempeño de la batería, lo cual es consistente con la corriente límite, cuyo valor base es de $i_{lim}$ ≈ 1,9 × 10⁶ A/m², que es mucho mayor a la corriente de operación (500 A/m²).

![Modelo concentrado frente a 1D](figures/P03_fig2_concentrado_vs_1d.png)

*Figura 2:* Comparación entre el modelo concentrado y modelo 1D.

En esta figura, se aprecia el efecto del espesor de la ACL. Con un espesor menor (19 µm), la diferencia más grande entre el resultado del modelo 1D y el concentrado es de 27,6%, mientras que con un espesor tres veces mayor, esta diferencia sube a 33,3%. Esto ocurre porque con una ACL más gruesa, los protones deben recorrer más distancia a través del ionómero, entonces $\eta_{proton}$ sube y aumenta el error del factor $2j_0$.

## 5. Conclusiones, limitaciones y trabajo futuro

Luego de todos los resultados, se puede responder a la pregunta del proyecto, al concluir que:

1. Disminuir la carga de Pt cuesta poco hasta 0,04 mg/cm². Así, la pérdida del ánodo queda en un 1% del voltaje de la celda (aumenta 7,5 mV). Con cargas menores de hasta 0,004 mg/cm², el voltaje perdido sube a un 4% (aumenta 41 mV).
2. El código base tiene un error sistemático por usar el factor $2j_0$. Ejecutándolo con la carga estándar de 0,4 mg/cm², el modelo concentrado subestima $\eta_{proton}$ en un 25%, y el error aumenta entre ambos modelos hasta un 33% al triplicar el espesor de la ACL.
3. La fuente del error del caso base depende de la carga de Pt. Con cargas altas, cercanas a 0,4 mg/cm², el error aparece por la conducción protónica producto de $2j_0$. Con cargas bajas de hasta 0,004 mg/cm², el error viene de linealizar la cinética. Por eso, el modelo concentrado no sirve para comparar cargas.
4. La AGDL no limita el desempeño en las condiciones de la batería. Bajo la inundación y corriente de operación, la AGDL no entrega pérdidas relevantes al ánodo.

No obstante, el modelo tiene sus limitaciones:

- Supone un anclaje de $j_0$ = 12 615 A/m², que equivale a la carga estándar de 0,4 mg/cm². Si bien la tendencia entre $j_0$ y $m_{Pt}$ es consistente, una estimación de $j_0$ hecha con la ecuación 8 de Dickinson & Rodríguez (2024), entrega un $j_0$ 4,6 veces menor al utilizado, por lo que la pérdida absoluta está anclada a una incertidumbre a ser corregida.
- Se asume que $i_{0,sp}$ y $a_{Pt}$ son constantes, pero en la realidad, dependen de cada electrodo y en la forma en la que se fabrica.
- El modelo base usa $D_{H_2}=D_{vw}$, es decir, que la difusividad del hidrógeno es igual a la del vapor de agua. Este hecho no cambia las conclusiones ya que se demostró que la AGDL no limita la celda. 
- El modelo está en estado estacionario, isotérmico y en modo descarga, evaluando solo HOR bajo condiciones controladas e ideales. En la realidad, la batería puede calentarse o enfriarse, alterando la cinética, y el régimen no necesariamente ser estacionario, y también, esta celda puede operar en modo descarga o carga (cinética HER).
- Se omite el efecto del envenenamiento de Pt y el crossover, cosas que sí ocurren en la realidad.
- Los parámetrso $\kappa_m$ y $s$ vienen de un solo punto de operación, pero pueden cambiar según las condiciones de la batería (corriente y SoC).

Ante todas estas limitaciones actuales, se propone para un trabajo futuro:

- Recalibrar la relación $j_0$ y carga de platino con datos experimentales precisos y con electrodos de cargas bajas de Pt.
- Simular la configuración de carga con cinética HER, otros valores de I y SoC.
- Acoplar el modelo 1D en `rfbmodel1D` y corregir la inconsistencia del factor $2j_0$ en el código base.
- Considerar la degradación del Pt por envenenamiento y crossover.
- Simular el régimen transiente y el modelo no isotérmico.

En conclusión, el modelo 1D permitió descubrir que se puede reducir la carga de Pt sin una pérdida de voltaje apreciable dentro de la celda (1% con 10 veces menos de Pt respecto a lo estándar), lo que da paso a redistribuir mejor el metal y, por ejemplo, crear más baterías al usar menos por cada una, aportando a la transición energética de Chile.

## 6. Estructura del repositorio y reproducción

Este repositorio parte de la copia docente de `rfbmodel1D` (Barros et al., 2026a; licencia MIT), cuyo código no se modificó. Los archivos propios del proyecto son:

| Archivo | Contenido |
|---|---|
| [`modelo.md`](modelo.md) | Modelo físico, esquema, modelo matemático y métodos numéricos |
| [`src/anodo_1d.py`](src/anodo_1d.py) | Modelo 1D estacionario del ánodo (ACL + AGDL), solución analítica de referencia y pruebas de verificación |
| [`notebooks/P03_Rebolledo.ipynb`](notebooks/P03_Rebolledo.ipynb) | Barrido de carga de Pt, comparación con el caso base, verificación (Tabla 1) y Figuras 1–4 |
| [`figures/`](figures/) | Esquema del ánodo y Figuras 1–4 publicadas en este README |
| [`README_curso.md`](README_curso.md) | README original de la copia docente del curso |

### Requisitos

Python 3.12 y las dependencias de `requirements.txt`.

### Pasos

```bash
git clone https://github.com/martinrebolledo-cyber/P03-anodo-HVRFB.git
cd P03-anodo-HVRFB
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e . && pip install -r requirements.txt && pip install ipykernel
```

Luego, abrir `notebooks/P03_Rebolledo.ipynb` en VS Code (o Jupyter), elegir el kernel `.venv` y ejecutar **Run All**. La primera ejecución toma alrededor de 1 minuto, porque simula la celda completa con `rfbmodel1D` para el caso base; después se reutiliza `resultados/P03_concentrado.csv`.

Las tablas y figuras se guardan en `resultados/` (carpeta no versionada). Las figuras publicadas en este README son copias de esas salidas en `figures/`.

| Salida | Descripción |
|---|---|
| `P03_tabla1_verificacion.csv` | Las 5 pruebas de verificación ([modelo.md](modelo.md), sección 4.5) |
| `P03_tabla2_carga_pt.csv` | Pérdida del ánodo frente a la carga de Pt (sección 4.1) |
| `P03_fig1_perfiles.png` | Perfiles η(z) y j_v(z) en la ACL, y c_H₂(y) en la AGDL |
| `P03_fig2_concentrado_vs_1d.png` | Modelo concentrado frente a 1D para L_ACL = 19 y 57 µm |
| `P03_fig3_agdl.png` | Pérdida agregada por la AGDL frente a la saturación y la corriente |
| `P03_fig4_principal_carga_pt.png` | Figura principal: pérdida del ánodo frente a la carga de Pt |

Prueba rápida del modelo 1D, sin el modelo de celda: `python src/anodo_1d.py`.


## Referencias

- ACERA A.G. (2026). *Capacidad instalada agosto 2026* [Estadísticas]. Recuperado en noviembre de 2026 de https://www.acera.cl/centro-de-informacion/
- Aluko, A., & Knight, A. (2023). A review on vanadium redox flow battery storage systems for large-scale power systems application. *IEEE Access, 11*, 13773–13793. https://doi.org/10.1109/ACCESS.2023.3243800
- Barros, J., Huerta Pérez, F. A. L., & Pino-Muñoz, C. A. (2026a). *rfbmodel-1D* (v1) [Software]. Zenodo. https://doi.org/10.5281/zenodo.22274872
- Barros, J., Huerta, F., & Pino-Muñoz, C. A. (2026b). *Dynamic water transport and the impact of membrane structural changes in H₂-X flow batteries* [Manuscrito].
- Coordinador Eléctrico Nacional. (2026). *Gráficos del SEN: generación real por tecnología y región, 01/07/2026–30/09/2026* [Plataforma de datos]. Recuperado en noviembre de 2026 de https://www.coordinador.cl/graficos-del-sen/
- Dickinson, E. J. F., & Rodríguez, O. (2024). Review—Modelling catalyst layer performance in device-scale polymer electrolyte membrane fuel cell simulation. *Journal of The Electrochemical Society, 171*(6), 064507. https://doi.org/10.1149/1945-7111/ad5408
- Fuller, T. F., & Harb, J. N. (2018). *Electrochemical Engineering*. John Wiley & Sons.
- IIQ3843. (2026). *P03 — Resistencias de transporte en la AGDL y la ACL del ánodo (versión 2, reducida)* [Guía de proyecto]. Pontificia Universidad Católica de Chile. Archivo `docs/proyectos/P03_anodo.md` del repositorio del curso.
- Kear, G., Shah, A. A., & Walsh, F. C. (2012). Development of the all-vanadium redox flow battery for energy storage: a review of technological, financial and policy aspects. *International Journal of Energy Research, 36*, 1105–1120. https://doi.org/10.1002/er.1863
- Rubio-Garcia, J., Cui, J., Parra-Puerto, A., & Kucernak, A. (2020). Hydrogen/vanadium hybrid redox flow battery with enhanced electrolyte concentration. *Energy Storage Materials, 31*, 1–10. https://doi.org/10.1016/j.ensm.2020.05.031
- Sun, Y., Brandon, N., Weiss, D., & Kucernak, A. (2026). The importance of non-ideality of protons and water in the open circuit potential modelling of redox flow battery aqueous electrolytes. *Journal of Power Sources, 661*, 238590. https://doi.org/10.1016/j.jpowsour.2025.238590
- U.S. Geological Survey. (2026). *Mineral commodity summaries 2026*. https://doi.org/10.3133/mcs2026

## Declaración de uso de IA

**Nombre:** Martín Rebolledo · **Proyecto:** P03 · **Fecha:** 09-12-2026

- [ ] No usé IA en este proyecto.
- [x] Usé IA para escribir, depurar o modificar el código.
- [x] Usé IA para documentar el código (comentarios, docstrings, instrucciones de ejecución).
- [x] Usé IA para elaborar o mejorar figuras o el esquema físico.
- [x] Usé IA para mejorar la estructura o la redacción del texto (uso desaconsejado; detalle abajo).
- [x] Otro uso (detalle abajo).

| Herramienta (nombre y versión) | Para qué se usó | Archivos o secciones afectadas | Cómo se verificó el resultado |
|---|---|---|---|
| Claude (Anthropic), Claude Opus 5.5, vía claude.ai | Escribir y depurar el código del modelo 1D y el notebook de análisis | `src/anodo_1d.py`, `notebooks/P03_Rebolledo.ipynb` | Al ejecutar el código completo, se revisaron que las 5 pruebas den, efectivamente, un error menor al 1%, pasando satisfactoriamente la verificación, con un orden 2 y con una simulación de celda que es coherente con el caso base. Se revisó el código por cada función para explicarlo y confirmarlo.|
| Ídem | Documentar el código: docstrings e instrucciones de reproducción | `src/anodo_1d.py`, README sección 6 | Para ello, se siguieron las instrucciones de reproducción en el disco local y que los docstrings describieran bien lo que hace cada función.|
| Ídem | Generar las figuras de resultados mediante el código; revisar la notación del esquema (elaboración propia en draw.io) | `figures/P03_fig1–4`, `figures/esquema_anodo.png` | Se comprobó mediante la coincidencia entre los datos de tablas y de las figuras. La notación del esquema se hizo para que coincidiera con `modelo.md`.|
| Ídem | Explicar la física y los métodos, proponer la estructura de cada sección y revisar los borradores señalando errores técnicos (sin redactar el texto) | `modelo.md` y `README.md` (todas las secciones) |Se contrastaron las explicaciones de la IA con los apuntes de la clase y papers. Cada corrección fue evaluada y redactada con palabras propias. Algunas sugerencias fueron erradas y corregidas.|
| Ídem | Transcribir a LaTeX las ecuaciones implementadas en el código y dar formato Markdown a tablas | `modelo.md` secciones 3–4 (ecuaciones, Tabla de nomenclatura, tablas de verificación y convergencia); README Tabla de la sección 4.1 y 4.2 | Se comparó cada ecuación del código de `anodo_1d.py` con las clases y los valores de los CSV de resultados con los de las tablas.|
| Ídem | Buscar y verificar fuentes (páginas y DOI en los PDF; fuente USGS) y dar formato APA a las referencias | Referencias de `modelo.md` y `README.md` | Se comprobaron los datos de los PDF citados, que los DOI correspondieran al paper y que funcionaran las URL.|

**a) Prompts y conversación:** la conversación completa con Claude está en [`ia/`](ia/).

**b) Cómo usé la información entregada por la IA:**

La IA entregó información vital con la cual fue posible la elaboración de todo el proyecto. Sin ella, la ejecución del código así como el análisis numérico eficaz habría sido mucho más lento. Se da fé de que toda la información que entregó la IA en sus outputs es coherente con la física y ecuaciones vistas en clase. Así mismo, los métodos numéricos demostraron una convergencia y coherencia bajo las distintas pruebas realizadas, por lo que, para este proyecto, las conclusiones son confiables.

La IA fue clave para orientar todo el proyecto, así como el dominio propio de los contenidos. Gracias a su aporte, se pudo comprender con éxito los métodos numéricos empleados y el acople de ecuaciones en el modelo, así como los criterios y razonamiento usados para la validación de todo el proyecto.

**c) Reflexión:** 

Si bien la IA entregó una respuesta satisfactoria en la mayoría de los casos, hubo un par de ocasiones cuya respuesta no fue lo que se esperaba, pero corrigió su error al hacérselo notar. Esto fue:

- Claude utilizó $\alpha =$ 0,5, que es inconsistente con n = 2. Luego, lo corrigió a 1.
- La IA sugirió que el error del caso base aumenta bajo cargas menores de Pt, lo cual se contradecía con el gráfico. Esto permitió deducir que la fuente de error depende de la carga de platino y que no existe una relación continua y predecible de este.

A pesar de esto, hubo una ocasión en la que la respuesta superó las expectativas. Esto ocurrió cuando Claude descubrió que el criterio de éxito interno de `fsolve` no era confiable, por lo que se prefirió utilizar una revisió explícita del residuo. Este hecho fue fundamental para la convergencia del código.

En conclusión, las respuestas de la IA fueron más que satisfractorias, pero todas deben revisarse con tal de no omitir detalles ni confiar a ciegas en sus conclusiones. Esta debe utilizarse con fin de optimizar el trabajo y acelerar ciertos pasos. 

El uso de inteligencia artificial debe ser crítico, riguroso veraz y responsable. Durante la elaboración de este proyecto, se da fé de que se cumplieron los criterios de uso de IA, y se declaró según dicta el programa del curso y la integridad académica.

**Firma:** Martín Rebolledo