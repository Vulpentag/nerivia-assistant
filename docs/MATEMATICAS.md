# Matemáticas de Nerivia
Cada resultado indica qué garantiza y qué NO.

## 1. Mono infinito (segundo lema de Borel-Cantelli)
Si los sucesos A_n son independientes y la suma de P(A_n) diverge, ocurren infinitos de ellos
con probabilidad 1. Con bloques de 9 teclas y 28 símbolos, p = 28^-9 en cada bloque y la suma
diverge: "hola neri" aparece infinitas veces.
No garantiza un plazo útil: 28^9 = 10 578 455 953 408 intentos de media.

## 2. Selección acumulativa
Si se conservan las letras correctas, cada posición es geométrica con p = 1/28 y el número de
rondas es el máximo de 9 geométricas: unas 80 de media. Exige conocer la solución.

## 3. Teorema de Bayes e intención
P(c | x) = P(x | c) P(c) / P(x).
Naive Bayes: puntaje(c) = log P(c) + Σ log P(f | c).
Laplace: P(f | c) = (n_fc + 1) / (n_c + V), con V = tamaño del vocabulario.
Supone independencia entre palabras (falso): no tratar su probabilidad como certeza.

## 4. Softmax
P_i = exp(s_i / T) / Σ exp(s_j / T). T baja: decide más; T alta: explora más.

## 5. Regla de sucesión (hábitos)
Tras k veces en n ocasiones, con prior uniforme: p = (k+1)/(n+2). Ej.: 8 de 10 = 75 %.
Sugerir solo si k >= 5 y p > 0,70. Supone que las ocasiones son comparables.

## 6. Muestreo de Thompson (respuestas)
Variante i: Beta(a_i, b_i), inicial Beta(1,1). Se sortea θ_i de cada una y se elige la mayor.
Tras valorar: a += 1 si gustó; b += 1 si no.
Para premios Bernoulli estacionarios e independientes, el arrepentimiento esperado crece como
O(log T) (Agrawal y Goyal, 2012; Kaufmann et al., 2012).
Con olvido, o si cambian tus gustos, esa garantía ya no se aplica.

## 7. Olvido
a' = 1 + γ(a-1), igual para b. Con γ = 0,98, la memoria efectiva es de unas
1/(1-γ) = 50 valoraciones de esa variante. El prototipo olvida solo al valorarla.

## 8. Similitud
cos(u,v) = u·v / (|u| |v|). Con feature hashing con signo, el producto escalar sin normalizar se
conserva en esperanza (Weinberger et al., 2009). Con 256 dimensiones hay colisiones.
Relevancia = coseno × exp(-Δt/τ) × importancia.

## 9. Cuándo preguntar (entropía de Shannon)
H = -Σ P(c) log2 P(c). Si H es alta o las dos primeras intenciones están cerca, preguntar.
El umbral se calibra con datos reales.
