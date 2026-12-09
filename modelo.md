# Modelo del ánodo en 1D de celda HVRFB

En este documento se desglosan todos los supuestos, ecuaciones teóricas y parámetros con los que se construyó este modelo.

## 1. Modelo físico

### 1.1 Sistema

La celda híbrida de hidrógeno y vanadio o HVRFB tiene a ambas especies coexistiendo en su estructura. En el cátodo, existe el par de especies químicas $\mathrm{VO_2^+}/\mathrm{VO^{2+}}$ en solución, el cual está separado del ánodo mediante una membrana de Nafion. En el ánodo, se encuentra el $\mathrm{H_2}$ en estado gaseoso, cuya reacción puede ser de oxidación (HOR) o reducción (HER) según la configuración de descarga o carga, respectivamente (Rubio-Garcia et al., 2020).

El sistema se enfoca, en particular, en la configuración de descarga en el ánodo de la HVRFB. Por ello, la reacción clave del modelo es la oxidación de hidrógeno (HOR) cuya $E^\circ = 0$ V vs SHE (Fuller & Harb, 2018):

$$\mathrm{H_2 \rightarrow 2H^+ + 2e^-}$$

Esta reacción ocurre gracias al catalizador de platino soportado en carbono (Pt/C) y el ionómero de Nafion. El primero tiene la función de catalizar la oxidación del hidrógeno, separándolo en protones y electrones. Estos últimos son desviados al circuito externo gracias a la conductividad del soporte de carbono, mientras que los protones son enviados hacia el cátodo a través del ionómero y el transporte en la membrana. Además, existe otro fenómeno resistivo en el ánodo producto de una capa difusora entre el ingreso de gas desde el canal y el catalizador (Dickinson & Rodríguez, 2024).

De esta manera, el ánodo se puede descomponer en cuatro bloques que ilustran el viaje del hidrógeno y los protones:

1. Canal: Alimentación de $\mathrm{H_2}$ gaseoso con una concentración de 42 mol/m³ (Barros et al., 2026a).
2. Capa difusora (AGDL): Compuesta de fibras de carbono conductoras de electrones y porosas con $\epsilon_{AGDL} = 0{,}6$ y un espesor de 171 µm que distribuye el hidrógeno gaseoso en forma homogénea por todo el espacio transversal del ánodo hacia el catalizador o capa catalítica (Barros et al., 2026a).
3. Capa catalítica (ACL): Es el corazón del ánodo donde ocurre la oxidación gracias al catalizador soportado de platino sobre carbono (Pt/C) combinado con el ionómero con su fracción volumétrica de $\epsilon_{io}=0{,}2$. Tiene un espesor de 19 µm. El carbono del soporte conduce electrones y el ionómero los protones. Su porosidad es de $\epsilon_{ACL} = 0{,}4$ (Barros et al., 2026a).
4. Membrana: Compuesta de Nafion, es conductora de protones y hace de puente para estos desde el ánodo hacia el cátodo con conductividad $\kappa_{m} \approx 5$ S/m (Barros et al., 2026a) en la cara del ánodo, pero depende de la hidratación (Barros et al., 2026b).

Todos los parámetros dimensionales relativos al espesor y porosidad vienen del archivo [`rfbmodel1D/parameters/params.py`](rfbmodel1D/parameters/params.py) del modelo `rfbmodel1D` (Barros et al., 2026a), mientras que la conductividad de la membrana viene de la simulación de celda completa (caso base, sección 1 de `notebooks/P03_Rebolledo.ipynb`). 

Luego, habiendo entendido la estructura, el modelo considera su dominio en una sola dimensión que ilustra la trayectoria 1D del hidrógeno a través del espesor de las capas. Así, se definen dos variables clave:

1. Variable $z$: Recorre ACL. Toma el valor $z = 0$ en la interfaz AGDL/ACL, y toma el valor de $z = L_{ACL}$ al final de la ACL, cuando empieza la membrana.
2. Variable $y$: Recorre la AGDL desde la ACL hasta el canal de donde ingresa el hidrógeno. Entonces, $y=0$ en la ACL e $y=L_{AGDL}$ en el canal.

En cuanto a los bordes del sistema (Barros et al., 2026b):

1. El canal tiene concentración fija de hidrógeno por el suministro constante.
2. Por la membrana sale toda la corriente iónica (protónica) $I$ de 500 A/m² en el modo descarga. 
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
|Primer orden en $c_{H_2}$, con $c_{H_2}$ uniforme en ACL y la interfaz |La ACL es mucho más delgada que la AGDL | Simplificación propia |
|$j_0 \propto m_{Pt}$ con $i_{0,sp}$ y $a_{Pt}$ constantes al cambiar la carga|Ecuación 8 de Dickinson & Rodríguez (2024) muestra a través de $j_0 = i_{0,sp} \cdot m_{Pt} \cdot a_{Pt}$ que si estos se mantienen constantes, entonces $j_0$ escala linealmente con la carga de Pt|Dickinson & Rodríguez (2024)|
|$j_0=12615$ A/m² de `params.py` corresponde a 0,4 mg Pt/cm²|Los 0,4 mg Pt/cm² es la carga comercial estándar en electrodos de hidrógeno de HVRFB|Rubio-Garcia et al. (2020) y Sun et al. (2026)|
|$\kappa_m$ y s se toman de la simulación de celda completa |Permite el acople con `rfbmodel1D`|Barros et al. (2026a)|

## 2. Esquema físico

![Esquema 1D del ánodo de H₂ de la HVRFB en modo descarga](figures/esquema_anodo.png)

*Figura 1:* Corte transversal del modelo del ánodo de HVRFB con condiciones de borde y sobrepotenciales.

En el esquema se observa el camino que sigue el hidrógeno, desde que ingresa en el canal, atraviesa la capa difusora y llega a la capa catalítica, paso que cuesta un $\eta_{conc}$. En esta, se oxida en la reacción catalítica con Pt, que tiene un costo de voltaje de $\eta_{act}$. Los electrones producidos viajan por el carbono de la ACL hasta el de la AGDL, que está conectada con el circuito externo, mientras que los protones se mueven por migración a través del ionómero hasta la membrana, paso que genera una pérdida $\eta_{proton}$. 

También se observan los dominios de $z$ en la ACL y de $y$ en la AGDL. Se ven las condiciones de borde como el valor de $i=0$  A/m² en $z=0$ y de $I = 500$ A/m² en $z=L_{ACL}$ y la concentración del canal de 42 mol/m³. Por último, en naranjo se ilustra el perfil de la reacción, de modo que en una zona de 3 µm junto a la membrana es donde esta se concentra.

Cabe mencionar que tanto en el esquema como en el modelo se omiten los balances de energía y momentum. El de energía porque el modelo es isotérmico, y el de momentum porque el transporte es sólo por difusión, sin convección. Sólo se resuelven los balances de masa de hidrógeno y los balances de carga (relativo a los protones).

## 3. Modelo matemático

### 3.1 Caso base: modelo concentrado de rfbmodel1D

El caso base es un modelo concentrado escrito en el código original. Este considera la capa catalítica como un solo volumen y la cinética ignora la concentración de hidrógeno.

Hace uso de la cinética de Butler-Volmer linealizada, ubicada en el bloque `BV_lumped`, válida cuando $\eta \ll RT/F$. Esta permite calcular el sobrepotencial de activación mediante:

$$\eta_{act} = \frac{I\,RT}{j_0\,n\,F}$$

El caso base también utiliza la siguiente fórmula del bloque `update_BC_membrane_anode`, que es de electrodos porosos para el sobrepotencial por migración de protones:

$$\eta_{proton} = \frac{I}{\kappa_{eff}\,c}\left[\coth(cL_{ACL}) - \frac{1}{cL_{ACL}}\right], \qquad c = \sqrt{\frac{2\,j_0\,n\,f}{\kappa_{eff}\,L_{ACL}}}$$

De estas dos ecuaciones se identifica una discrepancia en el factor $2j_0$ de la segunda, el cual no está en la primera. Esto corresponde a una brecha que vuelve necesario un nuevo modelo.

### 3.2 Capa catalítica (ACL)

En la capa catalítica coexisten dos funciones en el dominio de $z \in [0, L_{ACL}]$. Estas son:

1. $i(z)$ en A/m²: Densidad de corriente por migración de protones. Mide cuánta corriente viaja por protones en una sección transversal de la ACL en la posición $z$.
2. $\eta (z)$ en V: Es el sobrepotencial local, que varía porque varía el potencial del ionómero en la posición $z$, pues el del carbono es uniforme ($\sigma \gg \kappa$). En modo descarga, se define $\eta > 0$.

Estas funciones se ven involucradas en 5 ecuaciones clave para construir el modelo.

1. Conservación de carga: Viene del balance de protones en una sección infinitesimal de la ACL, donde los protones que salen de esta son los que entran más los que se generan por la reacción. Entonces, la derivada de $i$ es la velocidad de reacción por volumen vista como una corriente $j_v$ en A/m³. Notar que $\int_0^{L_{ACL}} j_v\,dz = I$, que es toda la corriente que se genera en la capa catalítica.

$$\frac{di}{dz} = j_v(\eta, c_{H_2})$$

2. Ley de Ohm en el ionómero: Los protones generados por la reacción se mueven por migración producto de un gradiente de potencial en el ionómero. Esta relación se puede expresar haciendo uso de la Ley de Ohm:

$$i = \kappa_{eff}\,\frac{d\eta}{dz}$$

Donde $\kappa_{eff}$ es una conductividad efectiva que viene de la relación de Bruggeman ya descrita.

De esta expresión se desprende que, como $i > 0$, $\eta$ crece en dirección a la membrana, lo que implica que los protones que aparecen lejos de ella, deben recorrer una mayor distancia a través del ionómero, lo cual tiene un mayor costo o más sobrepotencial. En otras palabras, la generación de protones y la reacción misma se concentra junto a la membrana, por lo que $j_v$ es mayor en esta zona al crecer con $\eta$ (aproximadamente 3 µm).

Combinando esta ecuación y la anterior, se obtiene:

$$\kappa_{eff}\,\frac{d^2\eta}{dz^2} = j_v(\eta, c_{H_2})$$


3. Cinética de Butler-Volmer: La tercera ecuación es la que permite cuantificar la corriente $j_v$. En esta, las dos variables a considerar son $\eta$ y $c_{H_2}$:

$$j_v = \frac{j_0}{L_{ACL}}\left[\frac{c_{H_2}}{c_{ref}}\,e^{\alpha_a f \eta} - e^{-\alpha_c f \eta}\right], \qquad f = \frac{F}{RT}$$

En la ecuación se identifica la rama anódica que caracteriza el aporte de HOR, mientras que el término de la rama catódica es el aporte de HER (reacción inversa). Como la batería está en modo descarga, domina HOR (HER es pequeña pero igual existe).

Es relevante notar que $j_v$ crece de forma exponencial con $\eta$ y es proporcional a $c_{H_2}/c_{ref}$: a mayor hidrógeno, más rápida es la reacción. Cuando $c_{H_2}=c_{ref}$ y $\eta = 0$ el sistema está en equilibrio. Asumiendo que el Pt está distribuido en forma homogénea, el término $j_0/L_{ACL}$ es cómo se reparte la corriente de intercambio en el volumen de la ACL (A/m³). Cabe mencionar también que $\alpha_a = \alpha_c = 1$, $n=2$ y $f=F/RT \approx 38$ V⁻¹ a 32°C.

Se considera que $c_{H_2}$ es uniforme en toda la ACL (para todo $z$), por lo que la concentración en la interfaz de la AGDL y ACL es igual a la de la ACL, $c_{int}=c_{H_2}$.

4. Cinética de Butler-Volmer linealizada: Cuando $\eta \ll RT/F \approx 26$ mV, la ecuación anterior se puede linealizar a:

$$j_v \approx A_v\,\frac{c_{H_2}}{c_{ref}}\,\eta, \qquad A_v = \frac{j_0\,n\,f}{L_{ACL}} \quad (\text{forma lineal})$$

Esto es válido en el caso base y al linealizar, $A_v$ cuantifica la corriente producida por volumen por volt de sobrepotencial (contiene a $n$ por $\alpha_a + \alpha_c = n$). Su utilidad consiste en que tiene solución analítica que se puede usar para verificar resultados del código. Además, para la carga de Pt estándar de 0,4 mg/cm², la forma lineal es válida, pero deja de serlo con cargas menores ($\eta$ sube). Esta misma se usa en el modelo concentrado en `BV_lumped`, donde se asume la carga de Pt estándar, por lo que la comparación es consistente.

5. Condiciones de borde: Por último, las condiciones de borde presentes en la capa catalítica indican la cantidad de corriente protónica que hay en $z=0$ (interfaz con AGDL) y al final de la capa ($z=L_{ACL}$), donde empieza la membrana. Se observan en la Figura 1.

$$i(0) = 0, \qquad i(L_{ACL}) = I$$

Ambas se miden en A/m², siendo nula al inicio de la ACL (AGDL no tiene ionómero, no conduce protones) y de 500 A/m² al final. En toda la simulación, estas dos condiciones imponen la corriente y son necesarias para resolver $\eta(z)$, ya que la ecuación combinada es de segundo orden.

### 3.3 Capa difusora (AGDL)

La AGDL se rige con una física más simple que la ACL, pues el único fenómeno que hay en esta es la difusión de hidrógeno gaseoso. Las ecuaciones de esta sección buscan cuantificar la cantidad de hidrógeno que logra atravesar la AGDL y finalmente llega a la ACL. Por ello, la AGDL se estudia con el dominio de la variable unidimensional $y \in [0,L_{AGDL}]$, que toma el valor de 0 en la cara de la ACL y $L_{AGDL}$ en el canal. Luego, en la AGDL, se define la función $c_{H_2}(y)$ que crece a medida que aumenta $y$ (ya que el flujo de hidrógeno se mueve en dirección contraria al crecimiento de $y$, ver Figura 1). Esta física es descrita por 5 ecuaciones:

1. Difusión por Ley de Fick: En la AGDL, el régimen es estacionario y no hay reacciones ni convección, por lo que el transporte se simplifica y la Ley de Fick queda:

$$\frac{d}{dy}\left(D_{eff}\,\frac{dc_{H_2}}{dy}\right) = 0$$

Corresponde a un balance de masa del $H_2$ donde todo lo que entra en $y$ es igual a lo que sale, por lo que el flujo es constante en toda la AGDL. Además, el transporte depende de $D_{eff}$, que es constante. Estos dos hechos hacen que el perfil sea lineal. La difusión efectiva viene del supuesto mencionado (sección 1.3):

$$D_{eff} = D_{H_2}\,[\epsilon_{AGDL}(1-s)]^{1{,}5}$$

En esta expresión está incluida la difusividad del hidrógeno, la corrección de Bruggeman por tortuosidad, el parámetro $s$ (que viene del transporte de agua de `rfbmodel1D`) y la porosidad $\epsilon_{AGDL}$. Esto es necesario ya que el gas en la realidad difunde más lento producto de los poros y el agua.

2. Condición del canal: Funciona como una condición de borde impuesta para el dominio de $y$. La concentración de hidrógeno en el canal es (ver Figura 1):

$$c_{H_2}(L_{AGDL}) = c_{canal} = 42\ \mathrm{mol/m^3}$$

3. Condición en la cara de ACL: Es la condición de borde de $y=0$ y la que conecta la AGDL con ACL:

$$D_{eff}\left.\frac{dc_{H_2}}{dy}\right|_{y=0} = N_{H_2} = \frac{I}{2F}$$

Donde $N_{H_2}$ es el flujo molar de hidrógeno que ingresa a la ACL. Este depende de la reacción, la cual exige una cantidad para generar $I=500$ A/m². Por Ley de Faraday, cada molécula de $H_2$ entrega 2 electrones, por lo que se consumen $I/(2F)$ moles de hidrógeno para cubrir dicha corriente, por metro cuadrado y por segundo. Como el hidrógeno va en dirección opuesta al valor de $y$, la concentración aumenta hacia el canal y $dc/dy > 0$, por lo que la ecuación queda positiva. Por último, recordar la relación $\int_0^{L_{ACL}} j_v\,dz = I$, la cual en el código se utiliza en esta ecuación para calcular $I/(2F)$, acoplando ambas capas.

4. Concentración en la interfaz: Viene de la linealidad del perfil de concentración en la AGDL, y se puede entender como la solución analítica de los tres puntos anteriores (ecuación 1 y condiciones de borde). 

$$c_{int} = c_{canal} - \frac{I\,L_{AGDL}}{2F\,D_{eff}}$$


La concentración en la interfaz $c_{int}$ es la concentración en el canal menos la caída. Esta última es proporcional a la corriente y al espesor de la AGDL, pues si se requiere más corriente, se necesita un mayor gradiente para movilizar más gas, y si el espesor es mayor, cuesta más trabajo atravesarlo. Por otra parte, la caída es inversa a $D_{eff}$, pues si la difusión es mejor, menos caída hay. Por último, la concentración que finalmente llega a la ACL, es la que entra a $j_v$. Esto cierra el acople entre ambas capas, de modo que la AGDL entrega $c_{int}$ y la ACL devuelve $N_{H_2}$.

5. Corriente límite: Es la corriente máxima que puede sostener la AGDL por la limitación del transporte de masa. Ocurre a una $I$ tal que $c_{int}=0$, pues el consumo de la ACL es tal que no hay concentración en la interfaz, entonces:

$$i_{lim} = \frac{2F\,D_{eff}\,c_{canal}}{L_{AGDL}}$$

No existe una corriente físicamente posible que sea mayor a $i_{lim}$ porque sería con concentración negativa. El código previene esto, deteniendo el cálculo si $I \geq i_{lim}$, funcionando como un criterio de verificación del modelo.


### 3.4 Descomposición de las pérdidas

En esta sección se ilustra cómo se calculan los sobrepotenciales de forma aislada, para identificar con exactitud $\eta_{conc}$, $\eta_{act}$ y $\eta_{proton}$. Esto se hace a través de 3 ecuaciones:

1. Sobrepotencial de concentración: Viene de la ecuación de Nernst por la diferencia de potenciales en equilibrio dada por el gradiente de concentración entre el canal y la interfaz, entonces:

$$\eta_{conc} = \frac{RT}{2F}\ln\frac{c_{canal}}{c_{int}}$$

La expresión cumple tres hechos importantes:
- El 2 viene de los electrones transferidos durante la reacción (n = 2).
- Si $c_{int}=c_{canal}$, no hay pérdidas.
- Si $c_{int}\to 0$, la pérdida tiende a infinito por la condición de corriente límite.

2. Pérdida total del ánodo: La pérdida total $\eta_{total}$ es la pérdida de la AGDL ($\eta_{conc}$) más la pérdida en la ACL:

$$\eta_{total} = \eta(L_{ACL}) + \eta_{conc}$$

Notar que $\eta$ es el sobrepotencial evaluado en $z=L_{ACL}$ porque es donde este se conecta con la membrana, y, por ende, la diferencia de potencial que recibe toda la celda (recordar que el potencial del carbono es uniforme). Este $\eta(L_{ACL})=\eta_{proton}+\eta_{act}$ combina las pérdidas por la activación y conducción protónica y se suma aparte $\eta_{conc}$ porque es de otra capa.

3. Separar pérdida cinética y de conducción protónica: La pérdida de la ACL es la suma de la cinética y la protónica:

$$\eta_{proton} = \eta(L_{ACL}) - \eta_{act}$$

El sobrepotencial de activación de una reacción uniforme es como si el ionómero no ofreciera resistencia, es decir, es el costo de activar la reacción, igual para toda la ACL (caso ideal donde $\eta=\eta_{act}$ para todo $z$). Para la forma lineal (como el caso base):

$$\eta_{act} = \dfrac{I}{A_v L_{ACL}} = \dfrac{I\,RT}{j_0\,n\,F}$$

En el modelo, también se usa la cinética de Butler-Volmer completa para $\eta_{act}$, la cual se resuelve numéricamente mediante la ecuación implícita:

$$j_0\left[e^{\alpha_a f\eta_{act}} - e^{-\alpha_c f\eta_{act}}\right] = I$$

Luego, la pérdida por conducción protónica es todo lo demás que se pierde, lo que hace que la reacción no sea uniforme y que la resta tenga sentido, como la desviación del escenario ideal. Al realizar la resta, se obtiene:

$$\eta_{proton}=\eta(L_{ACL}) - \frac{I}{A_v L_{ACL}} = \frac{I}{\kappa_{eff}\,c}\left[\coth(\nu) - \frac{1}{\nu}\right]$$

Esta expresión es consistente con el modelo base, ya que el término de la derecha coincide en cómo este define $\eta_{proton}$ con la diferencia de que este usa $2j_0$ en $c$, mientras que el modelo 1D usa $j_0$ (consistente con `BV_lumped`), revelando nuevamente la inconsistencia antes descrita. Cabe mencionar que esta es válida en la forma lineal con $c_{H_2} = c_{ref}$. Los otros parámetros de esta última expresión se definen en la sección 3.6.

### 3.5 Carga de platino

La densidad de corriente de intercambio es una función de la carga másica de platino por unidad de área en el catalizador, dada por:

$$j_0(m_{Pt}) = j_{0,base}\,\frac{m_{Pt}}{0{,}4\ \mathrm{mg\,cm^{-2}}}, \qquad j_{0,base} = 12615\ \mathrm{A\,m^{-2}}$$

Esta relación lineal permite evaluar la variable clave del proyecto y su efecto sobre el ánodo. Esta función se desprende de la ecuación 8 de Dickinson & Rodríguez (2024):

$$j_0 = i_{0,sp}\cdot m_{Pt} \cdot a_{Pt}$$

Considerando que $i_{0,sp}$ y $a_{Pt}$ son constantes, con la base de que $j_0 = 12615$ A/m² equivale a $m_{Pt}=0{,}4$ mg/cm² (sección 1.3), se puede justificar esta función. En el modelo 1D, se prueban distintas cargas de platino entre 0,004 y 0,4 mg/cm².

Ahora, se derivan varias relaciones producto de esta función:
- $A_v \propto m_{Pt}$: Viene de que $j_0$ entra a $A_v$.
- $\eta_{act} \propto 1/m_{Pt}$ (en la forma lineal): A mayores cargas de platino, menor es la pérdida.
- $\nu^2 \propto m_{Pt}$: Con menos cargas de platino, la reacción se reparte mejor por toda la ACL. Más detalle de esto en la sección 3.6.

En conclusión, disminuir la carga de platino aumenta la pérdida, pero también vuelve más uniforme el perfil unidimensional de la reacción.

### 3.6 Solución analítica de referencia

La solución analítica exacta de referencia tiene el rol de verificar los resultados del código y las conclusiones del modelo. En particular, respaldar el hecho de que la reacción se concentra en 3 µm de la ACL junto a la membrana. 

Esta solución es válida bajo la forma de cinética lineal y con $c_{H_2}=c_{ref}$ uniforme. Con estos supuestos, la ecuación diferencial que gobierna el modelo queda:

$$\kappa_{eff}\,\frac{d^2\eta}{dz^2} = A_v\,\eta$$

Luego, las condiciones de borde generan que $d\eta /dz = 0$ en $z=0$ dado que $i(0)=0$. Y también que $\kappa_{eff} d\eta /dz = I$ en $z=L_{ACL}$. Así, la solución analítica es:

$$\eta(z) = \frac{I\,\cosh(cz)}{\kappa_{eff}\,c\,\sinh(cL_{ACL})}, \qquad c = \sqrt{\frac{A_v}{\kappa_{eff}}}, \qquad \nu = cL_{ACL} = L_{ACL}\sqrt{\frac{A_v}{\kappa_{eff}}}$$

En esta expresión aparece nuevamente la variable adimensional $\nu$. El valor que esta toma entrega información clave del comportamiento electroquímico de la capa catalítica (Fuller & Harb, 2018):

- El valor de $\nu^2$ permite comparar la velocidad de reacción dada por $A_v$ con la conducción protónica dada por $\kappa_{eff}$.
- Si $\nu \ll 1$, entonces el perfil de la reacción es uniforme por la ACL y $\eta_{proton}$ es baja.
- Si $\nu \gg 1$, entonces el perfil no es uniforme y la reacción se concentra junto a la membrana.

Usando lo anterior en el caso base, $\kappa_{eff} \approx 0{,}45$ S/m y $\nu \approx 6{,}4$ (calculados con los parámetros de la sección 1.1), lo cual da una profundidad de penetración de $1/c = L_{ACL}/\nu \approx 3$ µm, lo cual se aprecia en la Figura 1 y corresponde a la zona de la ACL en la que se concentra la mayoría de la reacción. Además, al calcular $\eta(0)/\eta(L_{ACL})=1/\cosh(\nu)\approx 0{,}003$, se observa que, como en la forma lineal $j_v \propto \eta$, la reacción en $z=0$ es unas 300 veces más lenta que en la zona de mayor actividad de los 3 µm junto a la membrana.

Por otro lado, si se usa $2j_0$ del caso base, los resultados cambian. En este caso, $\nu \approx 9$, subestimando el espesor de la capa de mayor actividad. Así mismo, si se disminuye la carga de Pt a 0,004 mg/cm², $\nu \approx 0{,}64$, lo que distribuye casi uniformemente la reacción en toda la ACL.

Finalmente, con la forma lineal, el modelo numérico calcula un $\eta_{proton}$ cuya diferencia con la fórmula analítica genera un error de 0,46 %. 

### 3.7 Nomenclatura

| Símbolo | Significado | Unidad | Valor base |
|---|---|---|---|
| $I$ |Densidad de corriente que ingresa a la membrana desde la ACL| A/m² | 500 |
| $i$ |Corriente protónica en una sección transversal $z$ de la ACL | A/m² | — |
| $j_v$ |Generación volumétrica de corriente en la ACL | A/m³ | — |
| $j_0$ |Densidad de corriente de intercambio | A/m² | 12 615 |
| $\eta$ |Sobrepotencial en la ACL | V | — |
| $\kappa_m$ |Conductividad protónica de la membrana en la cara del ánodo| S/m | ≈ 5,0 |
|$\sigma$ |Conductividad electrónica del carbono |S/m | — |
| $\kappa_{eff}$ |Conductividad efectiva del ionómero mediante la relación de Bruggeman| S/m | ≈ 0,45 |
| $\epsilon_{io}$ |Fracción volumétrica del ionómero en la ACL | — | 0,2 |
| $\epsilon_{AGDL}$ |Porosidad de AGDL | — | 0,6 |
| $\epsilon_{ACL}$ |Porosidad de ACL | — | 0,4 |
| $s$ |Fracción de poros de la AGDL rellenos de agua líquida| — | ≈ 0,12 |
| $D_{H_2}$ |Difusividad del hidrógeno| m²/s | 1,055 × 10⁻⁴ |
| $D_{eff}$ |Difusividad efectiva del gas en AGDL | m²/s | ≈ 4,0 × 10⁻⁵ |
| $c_{H_2}$ |Concentración de hidrógeno en una sección transversal de la AGDL en la posición $y$ | mol/m³ | — |
| $c_{canal}$ |Concentración de hidrógeno en el canal | mol/m³ | 42 |
| $c_{ref}$ |Concentración de referencia de la cinética igual a la del canal | mol/m³ | 42 |
| $c_{int}$ |Concentración de hidrógeno en la interfaz AGDL/ACL | mol/m³ | — |
| $N_{H_2}$ |Flujo molar de hidrógeno entre AGDL y ACL | mol/(m²·s) | ≈ 2,6 × 10⁻³ |
| $L_{ACL}$ |Espesor de ACL | m | 19 × 10⁻⁶ |
| $L_{AGDL}$ |Espesor de AGDL | m | 171 × 10⁻⁶ |
| $n$ |Electrones transferidos por HOR | — | 2 |
| $\alpha_a,\ \alpha_c$ |Coeficiente de transferencia anódico y catódico, respectivamente| — | 1 |
| $A_v$ |Conductancia volumétrica de la reacción en la forma lineal | A/(m³·V) | ≈ 5,0 × 10¹⁰ |
| $\nu$ |Variable adimensional del electrodo poroso (reacción contra conducción) | — | ≈ 6,4 |
| $m_{Pt}$ |Carga de platino por unidad de área | mg/cm² | 0,4 |
| $F$ |Constante de Faraday | C/mol | 96 485 |
| $R$ |Constante de los gases ideales | J/(mol·K) | 8,314 |
| $T$ |Temperatura de operación de la celda | K | 305,15 |
| $f$ |Constante para los cálculos dada por $F/(RT)$ | V⁻¹ | ≈ 38 |
| $z,\ y$ |Variables con dominio unidimensional de ACL y AGDL, respectivamente | m | — |
|$\eta_{total},\ \eta_{act},\ \eta_{proton},\ \eta_{conc}$ | Sobrepotencial total, de activación, de conducción protónica y de concentración de hidrógeno, respectivamente |V | — |
|$c$ |Constante de la solución analítica |m⁻¹ |≈ 3,4 × 10⁵|
|$i_{lim}$|Corriente límite de la AGDL|A/m²|≈ 1,9 × 10⁶|
|$j_{0,base}$|Densidad de corriente de intercambio de referencia para 0,4 mg/cm²|A/m²|12 615|
|$i_{0,sp}$|Corriente de intercambio específica por área de Pt |A/m² Pt | — |
|$a_{Pt}$|Área específica de Pt |m² Pt/g Pt | — |

## 4. Métodos numéricos

### 4.1 Modelo base: rfbmodel1D

La raíz del modelo 1D nace del modelo base de celda completa del curso. De este se desprende el caso base y los parámetros $\kappa_m$ y $s$. En este se discretiza la celda completa con volúmenes finitos (`fv_mesh`), se escribe el problema como un sistema DAE (de ecuaciones diferenciales algebraicas) en la forma $F(t,y,y')=0$ en `dae_residual_full_cell`. El sistema se integra en el tiempo con la librería `solve_dae` con el método BDF, que usa fórmulas de diferenciación hacia atrás, siendo implícito y estable para modelos rígidos y se integra con tolerancias `atol` y `rtol` (Barros et al., 2026a).

El modelo base se usa como una descarga galvanostática, con $J = -500$ en el código, representando los $I = 500$ A/m² desde un SoC = 0,75. De la simulación, se obtiene $\kappa_m$ ≈ 5,0 S/m, $s$ ≈ 0,12 y las pérdidas de voltaje del modelo concentrado. Esta simulación se repitió para 5 valores distintos de $j_0$ (simulando diferentes cargas de platino) y dos espesores de ACL, cuyos resultados se observan en la Figura 2 del notebook (`notebooks/P03_Rebolledo.ipynb`) y se guardaron en `resultados/P03_concentrado.csv`.

### 4.2 Discretización de la ACL por volúmenes finitos

Este método ya es propio del modelo 1D. Lo primero que se hace es subdividir la ACL en $N$ volúmenes de igual espesor $\Delta z = L_{ACL}/N$. Luego, la incógnita es el sobrepotencial $\eta_k$ en el centro de cada volumen de control, y se calcula $i$ en las caras entre volúmenes. 

Para ello, se usa la Ley de Ohm escrita con diferencias. Las condiciones de borde entran como corriente impuesta en los extremos de la ACL, $i=0$ junto a la AGDL e $i=I$ junto a la membrana:

$$i_{k+1/2} = \kappa_{eff}\,\frac{\eta_{k+1} - \eta_k}{\Delta z}, \qquad i_{1/2} = 0, \qquad i_{N+1/2} = I$$

Por otro lado, se aplica la ecuación de conservación de carga a cada volumen, donde lo que sale por la derecha menos lo que entra por la izquierda menos lo que se genera debe ser nulo. Escribiéndola como diferencias y definiendo el residuo $R_k$ del volumen $k$ como lo que falta para cumplir la igualdad anterior, se obtiene:

$$R_k = i_{k+1/2} - i_{k-1/2} - j_v(\eta_k, c_{int})\,\Delta z = 0, \qquad k = 1, \dots, N$$

El método de volúmenes finitos es válido ya que conserva la carga y es el mismo que el del modelo base. Al sumar todos los residuos, las corrientes se cancelan de a pares de modo que $I -\sum j_v \Delta z = 0$, es decir, la carga se conserva sin importar el valor de $N$.

El último volumen tiene su $\eta_N$ al centro y no en la cara con la membrana, por lo que se extrapola media celda con la condición de borde para corregir este detalle: $\eta (L_{ACL})=\eta_N + I \Delta z/(2\kappa_{eff})$. Para todos los resultados, se usó una malla de $N=100$ volúmenes finitos.

### 4.3 Acople con la AGDL

Como la solución de la sección 3.3 muestra que el perfil de AGDL es lineal, no es necesario discretizarlo, pues tiene una solución exacta. Solo se añade la incógnita $c_{int}$ con una ecuación extra:

$$R_{N+1} = c_{int} - \left(c_{canal} - \frac{N_{H_2}\,L_{AGDL}}{D_{eff}}\right) = 0, \qquad N_{H_2} = \frac{1}{2F}\sum_{k=1}^{N} j_{v,k}\,\Delta z$$

En esta, se calcula $N_{H_2}$ con lo que se consume en la ACL (que depende de $j_v$) y con este se obtiene $c_{int}$. Luego, $c_{int}$ vuelve a entrar en $j_v$, por lo que ambas capas se resuelven a la vez y en ambos sentidos, es decir, están acopladas.

La AGDL también se resuelve con volúmenes finitos (con $N_{AGDL}=50$) para verificar el modelo. Se puede comprobar que el flujo que ingresa por el canal es igual a $I/(2F)$.

### 4.4 Sistema no lineal y solver

Hasta ahora, existen $N+1$ incógnitas por los $N$ valores de $\eta$ y $c_{int}$ y $N+1$ residuos. Usando Butler-Volmer completa, la cinética es no lineal y el sistema deja de ser lineal. Por ello, se resuelve con `scipy.optimize.fsolve`, que es un método tipo Newton que ajusta las incógnitas hasta que todos los residuos son aproximadamente nulos.

Para que funcione bien, hay que tener en cuenta:

- El escalamiento: Que todo se maneje en los mismos órdenes de magnitud, dividiendo los residuos de carga por $I$ y el de concentración por $c_{canal}$. Así, el solver considera a todas las ecuaciones con el mismo peso.
- Valor inicial: Se usa como valor inicial un $\eta$ uniforme e igual a $\eta_{act}$ lineal de la sección 3.4, igual a $I/(A_v L_{ACL})$, siendo buena aproximación y acelerando la convergencia del método.
- Tolerancia: El criterio de convergencia se define explícitamente como un residuo máximo $< 10^{-8}$. No se utiliza el criterio del solver interno porque resultó ser poco fiable durante el desarrollo.
- Para la descomposición de pérdidas, el $\eta_{act}$ de Butler-Volmer de la sección 3.4 se resuelve mediante la ecuación implícita y con el método de bisección mejorado (`scipy.optimize.brentq`) en el intervalo $[0,2]$ V.
- Protección del código: Se agrega el criterio de parada del cálculo si $I \geq i_{lim}$.

### 4.5 Verificación

Para verificar el desempeño del código, se realizaron 5 tests independientes que constatan la consistencia de la resolución de las ecuaciones. La tabla se genera con las condiciones I = 500 A/m², $\kappa_m=$ 4,99 S/m, $s$ = 0,12 y $N = 50$:

| Test | Se compara | Valor 1D | Referencia | Error |
|---|---|---|---|---|
| 1. Conservación de carga | $\int_0^{L_{ACL}} j_v\,dz$ frente a $I$ | 500,0 A/m² | 500 A/m² | 0 % |
| 2. Conservación de H₂ | Flujo en el canal frente a $I/(2F)$ | 2,5911 × 10⁻³ mol/(m²·s) | 2,5911 × 10⁻³ mol/(m²·s) | 2 × 10⁻⁹ % |
| 3. Solución analítica | $\eta_{proton}$ 1D frente a la fórmula (3.6) | 2,104 mV | 2,094 mV | 0,46 % |
| 4. Independencia de malla | $\eta(L_{ACL})$ con $N = 50$ frente a $N = 100$ | 2,365 mV | 2,358 mV | 0,31 % |
| 5. Caso límite | $L_{AGDL} \to 0$: $c_{int}$ frente a $c_{canal}$ | 42,000 mol/m³ | 42 mol/m³ | 2 × 10⁻⁷ % |

Estos resultados también se pueden visualizar en la Tabla 1 del notebook. Los Test 1 y 2 comprueban la conservación de carga y masa, respectivamente, el 3 comprueba la consistencia con la solución exacta y se usa $2j_0$ como el caso base para comparar en los mismos términos. El 4 verifica la independencia de la malla con el resultado y el 5, el caso límite físico. Todos los tests se aprueban con éxito al tener un error menor al 1%. Estos se ejecutan y verifican con la función `verificar` en `src/anodo_1d.py`.

### 4.6 Estabilidad y precisión

En esta sección se evalúa la convergencia de la malla a través de $\eta_{proton}$ a medida que se usan más y más volúmenes finitos:

| $N$ | $\eta_{proton}$ [mV] | Error [%] | Orden observado |
|---|---|---|---|
| 25 | 2,1326 | 1,82 | — |
| 50 | 2,1041 | 0,46 | 1,99 |
| 100 | 2,0969 | 0,11 | 2,00 |
| 200 | 2,0951 | 0,029 | 2,00 |
| 400 | 2,0946 | 0,0072 | 2,00 |

A medida que se duplica y refina la malla, el error baja a una cuarta parte, lo que se interpreta como orden 2. El error se calcula respecto a la fórmula analítica de la sección 3.6 con $2j_0$ y sin la AGDL. Esto confirma que la discretización funciona y que los volúmenes finitos están bien implementados. Con la malla de 100, el error es de un 0,11%, que es mucho menor al de las diferencias analizadas (entre 7 y 28%), por lo que el error numérico no afecta a las conclusiones.

Finalmente, el problema numérico se puede definir como estable debido a cuatro motivos:

- Es estacionario, no hay riesgos por inestabilidad temporal.
- La matriz del sistema es tridiagonal en la forma lineal y bien condicionada, un volumen depende solo de sus vecinos.
- La exponencial de la cinética de Butler-Volmer no se desborda en el rango estudiado ($\eta < 50$ mV, entonces $f\eta < 2$) y se controla con el escalamiento, el valor inicial y la revisión explícita del residuo.
- La protección con la corriente límite evita que el código use soluciones que son físicamente imposibles.

## Referencias

- Barros, J., Huerta Pérez, F. A. L., & Pino-Muñoz, C. A. (2026a). *rfbmodel-1D* (v1) [Software]. Zenodo. https://doi.org/10.5281/zenodo.22274872
- Barros, J., Huerta Pérez, F. A. L., & Pino-Muñoz, C. A. (2026b). *Dynamic water transport and the impact of membrane structural changes in H₂-X flow batteries* [Manuscrito no publicado]. Material del curso IIQ3843, Pontificia Universidad Católica de Chile.
- Dickinson, E. J. F., & Rodríguez, O. (2024). Review—Modelling catalyst layer performance in device-scale polymer electrolyte membrane fuel cell simulation. *Journal of The Electrochemical Society, 171*(6), 064507. https://doi.org/10.1149/1945-7111/ad5408
- Fuller, T. F., & Harb, J. N. (2018). *Electrochemical Engineering*. John Wiley & Sons.
- IIQ3843. (2026). *P03 — Resistencias de transporte en la AGDL y la ACL del ánodo (versión 2, reducida)* [Guía de proyecto]. Pontificia Universidad Católica de Chile. Archivo `docs/proyectos/P03_anodo.md` del repositorio del curso.
- Rubio-Garcia, J., Cui, J., Parra-Puerto, A., & Kucernak, A. (2020). Hydrogen/vanadium hybrid redox flow battery with enhanced electrolyte concentration. *Energy Storage Materials, 31*, 1–10. https://doi.org/10.1016/j.ensm.2020.05.031
- Sun, Y., Brandon, N., Weiss, D., & Kucernak, A. (2026). The importance of non-ideality of protons and water in the open circuit potential modelling of redox flow battery aqueous electrolytes. *Journal of Power Sources, 661*, 238590. https://doi.org/10.1016/j.jpowsour.2025.238590