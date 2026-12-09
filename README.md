# Ánodo de H₂ de una HVRFB: Modelo 1D, pérdida anódica y efecto de la carga de Pt

**Autor:** Martín Rebolledo · **Supervisor:** Cristóbal Castillo · IIQ3843, UC, 2026

[Resumen de 3–4 frases: qué hiciste y el resultado principal]

![Pérdida del ánodo frente a la carga de Pt](figures/P03_fig4_principal_carga_pt.png)

*Figura 1.* Pérdida de potencial anódico frente a distintas cargas de Pt.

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

## 3. Modificación del código

## 4. Resultados y análisis: caso base frente a caso nuevo

## 5. Conclusiones, limitaciones y trabajo futuro

## 6. Estructura del repositorio y reproducción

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