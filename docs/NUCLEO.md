# Núcleo probabilístico (prototipo)

> **Estado:** prototipo verde en Blood, con pruebas. No es todavía el núcleo
> de producción ni está conectado al prototipo de voz.
>
> **Última actualización:** 1 de enero de 2027

Este documento describe lo que **ya existe y se ejecuta** del núcleo
probabilístico de Nerivia: features de texto, Naive Bayes online, router de
especialistas, charla reflexiva y memoria episódica en RAM. El diseño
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
7. **Registro**: cada turno se guarda como episodio en memoria (solo RAM),
   salvo los turnos de crisis.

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
| `src/nucleo.blood` | Integración del turno, semilla NB, confirmación, crisis | 15 |
| **Total en módulos del núcleo** | | **50** |

Con las pruebas que ya existían y las 4 de memoria persistente, `blood test`
suma **85 pruebas** en verde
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

La CLI crea un núcleo nuevo en cada ejecución: la memoria y lo aprendido en
línea **no se guardan entre invocaciones** todavía.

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

- **Memoria del núcleo en RAM**: ya existe un almacén JSONL persistente con
  permisos `600`, correcciones y borrado append-only en
  `src/memoria_disco.blood` (ver [MEMORIA.md](MEMORIA.md)), pero
  `nucleo.respond` todavía no lo lee ni escribe. Tampoco hay olvido por
  límite de episodios o antigüedad; el decaimiento solo reduce la relevancia
  al consultar.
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
- **Conocimiento enseñado**: no existe todavía `knowledge.jsonl` ni el flujo
  «no sé → enséñame».

## Siguientes pasos

1. Ampliar la semilla con frases reales y balancear clases; calibrar
   `CONF_MIN`/`MARGIN_MIN` con un corpus pequeño y un flujo de confirmación
   que espere respuesta antes de actuar.
2. Conectar el almacén JSONL (`memoria_disco`) al núcleo y añadir perfil y
   olvido por antigüedad.
3. Conectar `nucleo.respond` al helper de voz y medir latencia real,
   manteniendo la red de crisis antes que cualquier otro experto.

Cada paso debe venir con pruebas en Blood y actualizar este documento con lo
que realmente funcione.
