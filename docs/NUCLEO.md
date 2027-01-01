# Núcleo probabilístico (prototipo)

> **Estado:** prototipo verde en Blood, con pruebas. No es todavía el núcleo
> de producción ni está conectado al prototipo de voz.
>
> **Última actualización:** 1 de enero de 2027

Este documento describe lo que **ya existe y se ejecuta** del núcleo
probabilístico de Nerivia: features de texto, Naive Bayes online, router de
especialistas, charla reflexiva, red de crisis y memoria (RAM + JSONL cuando
la CLI lo conecta). El diseño
completo —incluido lo que falta— está en [DISENO.md](DISENO.md) (§7) y
[MATEMATICAS.md](MATEMATICAS.md).

## Qué hace hoy

Un turno de prueba entra como texto y sale con:

1. **Red de seguridad de crisis** (`src/crisis.blood`): antes que cualquier
   otro experto detecta expresiones de riesgo, responde con teléfonos de ayuda
   (Chile: `*4141` y `131`) y mantiene estado de cuidado durante la sesión.
   Las frases hechas («me muero de risa», «me voy a cortar el pelo») no
   disparan el aviso.
2. **Percepción**: normalización, tokens, features con prefijo (`w:` palabra,
   `b:` bigrama, `c:` trigrama) y vector hash de 256 dimensiones.
3. **Comprensión**: plantillas exactas de `src/intents.blood` + Naive Bayes
   multinomial online con suavizado de Laplace y softmax.
4. **Router**: softmax sobre cinco especialistas (`orden`, `opencode`,
   `charla`, `memoria`, `desconocido`) a partir de la plantilla, la
   predicción Bayes y pistas léxicas.
5. **Respuesta**: orden con app conocida, descripción de tarea OpenCode,
   reflejo ELIZA, recuperación de memoria por coseno × recencia o un «no lo
   sé» honesto.
6. **Aprendizaje en línea**: `Nucleo.corregir(texto, intencion)` suma un
   ejemplo etiquetado; el siguiente turno ya usa el conteo actualizado.
7. **Registro**: cada turno normal se guarda como episodio en memoria RAM y,
   si el núcleo está conectado al JSONL (CLI `nucleo` y `chat`), también como
   línea `episodio` en `memoria.jsonl`. Los turnos de crisis no se guardan.

Todo es local, determinista y sin nube, LLM ni GPU.

## Archivos

| Archivo | Qué contiene | Pruebas |
|---|---|---:|
| `src/features.blood` | Tokens, features, FNV-1a, vector hash 256, coseno | 5 |
| `src/classifier.blood` | Naive Bayes online, Laplace, softmax, `predict` | 3 |
| `src/intents.blood` | Plantillas, motor de ejemplo y ejemplos generados | 8 |
| `src/router.blood` | Evidencias, pesos por especialista, softmax | 6 |
| `src/reflection.blood` | Reglas ELIZA, reflejo de pronombres, honestidad | 4 |
| `src/memoria.blood` | Episodios, relevancia con decaimiento, top-k | 4 |
| `src/crisis.blood` | Red de seguridad de crisis, estado de sesión, frases hechas | 5 |
| `src/nucleo.blood` | Turno, semilla NB, confirmación, crisis, conexión JSONL | 18 |
| **Total en módulos del núcleo** | | **53** |

Con las pruebas que ya existían y las de memoria persistente, `blood test`
suma **121 pruebas** en verde
(el conteo exacto lo imprime `blood test`).

## Uso

```sh
blood run -- nucleo "Abre Firefox, por favor"
blood run -- nucleo "Me siento cansado"
blood run -- nucleo "Abre OpenCode y escribe una función en Blood"
blood run -- nucleo "recuerdas lo de firefox"
blood run -- nucleo "xyzzy plugh"
```

Salida real de la primera orden (resumida):

```text
texto: abre firefox por favor
plantilla: abrir_app
intencion NB: abrir_app (0.9516...)
experto: orden (0.9945...)
  P(orden) = 0.9945...
  ...
respuesta: Vale, abriendo firefox.
```

La CLI crea un núcleo nuevo en cada ejecución, pero lo conecta a
`memoria.jsonl`: los episodios y hechos vigentes se recuperan entre
invocaciones (`guardado: ep_00N` al final de la salida) y lo aprendido en
línea con `Nucleo.corregir` sigue viviendo solo en RAM.

## Algoritmos concretos

- **Vector hash**: cada feature activa `fnv1a(feature) % 256` con signo
  según el bit siguiente del hash; luego se normaliza a longitud 1.
- **Coseno**: `u·v / (|u| |v|)`; devuelve 0 si algún vector es nulo.
- **Naive Bayes**: `puntaje(c) = log P(c) + Σ log P(f | c)` con
  `P(f | c) = (n_fc + 1) / (n_c + V)`, `α = 1`, y clases = intenciones.
- **Softmax estable**: se resta el puntaje máximo antes de `exp` para evitar
  desbordamiento. Temperatura inicial `1.0`.
- **Router**: `P(experto | x) = softmax(Σ w_e,f · x_f)` con pesos escritos a
  mano. La plantilla exacta empuja fuerte `orden` u `opencode`; primera
  persona sin orden empuja `charla`; pista de memoria empuja `memoria`.
- **Memoria**:
  `relevancia = coseno(frase, episodio) × exp(-Δt / τ) × importancia`, con
  `τ = 14 días` y umbral mínimo `0.12` para responder un recuerdo.

## Límites conocidos (honestidad)

- **Memoria persistente conectada, con límites**: la CLI conecta el núcleo al
  JSONL (`memoria.jsonl`, permisos `600`, correcciones y borrado append-only;
  ver [MEMORIA.md](MEMORIA.md)). Carga los registros vigentes al arrancar y
  guarda cada turno normal; la recuperación persistida es por palabras, no
  semántica. `Nucleo.new()` sin conectar sigue siendo solo RAM. No hay todavía
  perfil (`profile.json`), conocimiento enseñado, compactación automática ni
  poda por antigüedad; el decaimiento solo reduce la relevancia al consultar.
  La compactación de episodios es explícita por CLI. Las órdenes enseñadas
  (`orders.jsonl`, [ORDENES.md](ORDENES.md)) se cargan al conectar y se
  resuelven por frase exacta normalizada. La recuperación desde disco prueba
  palabras útiles y, si no hay coincidencia, coseno del vector hash
  ([MEMORIA.md](MEMORIA.md)). El lanzador con lista cerrada vive en
  `src/launcher.blood` ([APPS.md](APPS.md)).
- **Pesos del router fijos**: no se ajustan con recompensas del usuario.
  Tampoco hay todavía pesos aprendidos de respuestas (bandido/Thompson) en
  Blood; siguen en el boceto Python `prototipo/nerivia_mono.py`.
- **Semilla NB**: se genera desde las plantillas de `intents.blood` (hasta 8
  ejemplos por intención, repartidos entre variantes) y se completa con
  ejemplos manuales para charla, memoria y desconocido. Aún faltan frases
  reales y ajustar el peso para que las clases no queden desbalanceadas.
- **Umbrales provisionales**: `CONF_MIN = 0.55` y `MARGIN_MIN = 0.15` marcan
  `needs_confirmation` en órdenes sin plantilla; la CLI muestra
  `confirmacion: si`. No están calibrados con corpus real ni existe todavía
  un flujo de acción pendiente que espere un «sí» del usuario.
- **Alias de apps**: no se aprende `X → app_id` ni se añaden `hotwords`.
- **OpenCode**: el núcleo solo describe qué haría; no ejecuta procesos.
- **Voz**: el helper de voz no llama todavía a este núcleo; el camino
  `run`/`diagnose` sigue usando wake + gramática actual.
- **Crisis**: la red de seguridad ya está portada a Blood (`src/crisis.blood`)
  y se ejecuta antes que ELIZA. Es una lista de expresiones, no un diagnóstico:
  requiere revisión con formación en salud mental y confirmar país/teléfonos
  antes de publicar. No usar este prototipo como acompañante emocional.
- **Conocimiento enseñado**: ya existe `knowledge.jsonl` y el flujo «no sé →
  enséñame» para hechos en el chat de terminal (ver
  [CONOCIMIENTO.md](CONOCIMIENTO.md)); `nerivia nucleo` todavía no consulta
  conocimiento enseñado. Los alias de apps viven en `profile.json`
  ([PERFIL.md](PERFIL.md)) y el chat los resuelve; faltan enseñanza de órdenes
  seguras, lanzador real de apps, corrección y olvido.
- **Chat gráfico**: la maqueta HTML sigue sin hablar con el núcleo Blood; el
  chat persistente es el de terminal (`nerivia chat`).

## Siguientes pasos

1. Ampliar la semilla con frases reales y balancear clases; calibrar
   `CONF_MIN`/`MARGIN_MIN` con un corpus pequeño y un flujo de confirmación
   que espere respuesta antes de actuar.
2. Añadir enseñanza de órdenes seguras y búsqueda semántica sobre el JSONL (o
   índice reconstruible). La corrección/olvido de conocimiento, el borrado
   total y la compactación explícita ya existen.
3. Conectar `nucleo.respond` al helper de voz y medir latencia real,
   manteniendo la red de crisis antes que cualquier otro experto.

Cada paso debe venir con pruebas en Blood y actualizar este documento con lo
que realmente funcione.
