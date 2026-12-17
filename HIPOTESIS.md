# Hipótesis del experimento (3.2)

> Escrita y con commit **antes** de correr el experimento completo (`python experimento.py`); hasta ahora
> solo se había corrido la prueba rápida del código (`--rapido`). Este archivo junta dos versiones
> previas, que siguen en el historial con su fecha: la de Julián León (commit `4261e1c`, 17 dic 2026,
> 00:47) y la de María Emilia Granda (commits `f02d292`, 00:04, y `b80e2eb`, 00:08).
>
> Uso de IA: la hipótesis es un trabajo conjunto de los dos integrantes, con Claude Code como apoyo. Parte
> del razonamiento salió de preguntas guiadas. Claude Code también corrigió el dictado, ayudó a redactar el
> texto (incluidas H2 y H3) a partir del dictado y los pedidos de los integrantes, propuso la regla de 3 de 5
> y juntó las dos versiones. El detalle está en la declaración de uso de IA del informe.
> (Esta nota se actualizó después de empezar la corrida; las predicciones no cambiaron.)

## 1. En qué coincidimos (hipótesis general)

El camino directo será más rápido que el de Independent Set en todos los tamaños. Las dos versiones lo
atribuyen a que el programa del grafo es más grande y a que abre más nodos de branch and bound. También
coinciden en que el directo llega a un n mayor dentro de 60 s.

## 2. Nuestras razones

### Versión de Julián

Creemos que el camino directo va a ser mucho más rápido, en todos los tamaños.

La cantidad de interruptores (variables 0/1) en el grafo crece un montón, por la cantidad de vértices
que hay. Con n = 200 son más de 2300 interruptores más que en el directo. La cantidad de reglas
igualmente crece un montón, por todas las aristas que hay que poner para no incluir los opuestos.

En el directo las ramas avanzan parejo: si ya sabemos el valor de una variable, sea 1 o 0, únicamente
nos toca decidir las otras.

En el grafo, cuando se elige un vértice, ya se satisface todo ese triángulo y se ponen en 0 los
opuestos. Pero cuando no se elige, todavía quedan un montón de opciones, porque lo único que dice es
que no se eligió ese vértice para esa cláusula. Como esa rama deja tanto por decidir, creemos que el
grafo abre más nodos.

### Versión de María Emilia

El camino directo será más rápido en todos los tamaños, y la diferencia crecerá con n.

1. *Tamaño.* El programa directo tiene n variables y m restricciones. El de Independent Set tiene
   3m variables (un vértice por literal) y |E| + 1 restricciones: 3m aristas de los triángulos más
   una por cada par x_i / ¬x_i en cláusulas distintas. Con m = round(4.26 n), contando sin resolver
   nada, para n = 100 son 100 variables y 426 restricciones contra 1278 variables y 5365
   restricciones: unas 13 veces más variables y 12 veces más restricciones. Cada nodo de branch and
   bound resuelve un programa lineal más grande.
2. *Relajación.* En los dos caminos la relajación lineal es inútil como cota: con todo en ½, cada
   cláusula da 3/2 ≥ 1 en el directo, y en Independent Set cada arista da ½ + ½ = 1 ≤ 1 y la suma da
   3m/2 ≥ m. Las dos relajaciones son factibles siempre, también en las fórmulas insatisfacibles, así
   que ninguna poda por cota y los dos dependen de ramificar. La relajación no favorece a ninguno.
3. *Espacio de búsqueda.* El directo ramifica sobre las n variables de la fórmula (2^n
   asignaciones). Independent Set ramifica sobre 3m vértices y tiene muchas soluciones equivalentes:
   una misma asignación corresponde a muchos independientes, según qué literal verdadero se elija en
   cada cláusula. Esa simetría hace que branch and bound explore más nodos para probar un «no».
   El presolve de HiGHS podría detectar los triángulos como cliques y achicar la diferencia, pero no
   esperamos que la elimine.

## 3. En qué diferimos

**Por qué el grafo abre más nodos.** Julián: al no elegir un vértice, esa rama deja mucho por decidir.
María Emilia: hay muchas soluciones equivalentes, y esa simetría hace explorar más para probar un «no».

**Hasta qué tamaño n llega cada uno dentro de 60 s.**

*Julián.*
El grafo se pasa antes de los 60 s y el directo llega a un n mayor, por varios tamaños de la lista
20, 40, 60, 80, 100, 150, 200. Contamos que un camino llega a un tamaño si resuelve al menos 3 de las
5 fórmulas.

*María Emilia.*
Las fórmulas están en el umbral m ≈ 4.26 n, donde 3-SAT aleatorio es más difícil y la mitad de las
instancias son «no», que obligan a recorrer todo el árbol. Esperamos que el directo resuelva todas
las instancias hasta n ≈ 80 y empiece a fallar por tiempo en n = 100–150, y que el camino por
Independent Set resuelva todas hasta n ≈ 40 y empiece a fallar en n = 60–80.

**Qué cuenta como llegar.** Julián: al menos 3 de las 5 fórmulas. María Emilia: todas. El experimento
mide la fracción resuelta, así que se pueden revisar las dos reglas.

---

# Hipótesis secundarias (para las amenazas a la validez de 3.4)

Escritas y con commit antes de ver cualquier resultado del experimento principal y antes de correr el
experimento de H2.

## H2. La proporción cláusulas/variables cambia la dificultad

**Pregunta.** ¿Las fórmulas con m = 4.26 n son las más difíciles, o el generador produce instancias
fáciles?

**Predicción.** Con n fijo, el tiempo y los nodos de branch and bound de los dos caminos tendrán un
pico cerca de m/n ≈ 4.26 y bajarán hacia los dos lados:

- con pocas cláusulas (m/n = 3) casi todas las fórmulas serán «sí» y tendrán muchas soluciones, así
  que el solver encontrará una pronto;
- con muchas cláusulas (m/n = 6) casi todas serán «no» y la contradicción aparecerá con poco
  ramificado;
- cerca de 4.26, alrededor de la mitad serán «sí» y la otra mitad «no», y serán las más lentas.

Esperamos que el camino directo sea más rápido que el de Independent Set en todas las proporciones,
como en la hipótesis principal.

**Por qué.** Moore y Mertens, *The Nature of Computation*, §14.1.1 y figura 14.2, reportan para
3-SAT aleatorio un umbral α_c ≈ 4.267: por debajo casi todas las fórmulas son satisfacibles y por
encima casi ninguna. En §14.1.2 y la figura 14.3 muestran que el algoritmo DPLL tarda más cerca del
umbral. `generar_3sat` sigue ese modelo: cada cláusula elige tres variables distintas al azar y niega cada una con probabilidad ½.

**Experimento.** n = 60; m/n ∈ {3, 3.5, 4, 4.26, 4.5, 5, 6}; 5 fórmulas por proporción con semilla
fija; límite de 60 s; los dos caminos. Se mide la fracción de «sí», el tiempo mediano, los nodos y la
fracción resuelta dentro del límite.

## H3. Las instancias «no» cuestan más que las «sí»

**Pregunta.** ¿Demostrar que una fórmula no tiene solución cuesta más que encontrar una solución?

**Predicción.** En los dos caminos, las instancias «no» tendrán más nodos de branch and bound y más
tiempo que las «sí» del mismo tamaño, y la diferencia crecerá con n.

**Por qué.** Para responder «sí», branch and bound puede parar en cuanto encuentra una solución
entera factible, aunque no haya explorado todo el árbol. Para responder «no» tiene que descartar
todas las ramas, y como la relajación con todo en ½ es factible siempre (ver la hipótesis
principal), casi ninguna rama se poda por infactibilidad de la relajación.

**Experimento.** Ninguno nuevo: se separan por respuesta («sí» / «no») las mediciones del
experimento principal (`resultados/experimento.csv`), por tamaño y por camino.
