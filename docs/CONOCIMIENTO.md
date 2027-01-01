# Conocimiento enseñado de Nerivia (JSONL)

> **Estado:** prototipo funcional en Blood con pruebas. Guarda hechos
> pregunta → respuesta enseñados por el usuario en `knowledge.jsonl` con
> permisos `600`. El chat de terminal ya ejecuta el flujo «no sé → enséñame»;
> los hechos se pueden corregir y borrar con líneas nuevas append-only desde
> la CLI o desde el chat («no es eso, es X» / «olvida eso» tras una respuesta
> enseñada). La enseñanza de órdenes todavía no existe. Los alias de apps viven en `profile.json` ([PERFIL.md](PERFIL.md)).
> La maqueta HTML no está conectada. Las órdenes seguras se guardan aparte en
> `orders.jsonl` ([ORDENES.md](ORDENES.md)).

`knowledge.jsonl` es la memoria de conocimiento general de Nerivia: hechos que
el usuario le enseñó cuando ella dijo que no sabía. No es un LLM ni una base de
conocimiento universal; si no hay una entrada, se dice con honestidad.

## Archivos

```text
~/.local/share/nerivia/knowledge.jsonl        fuente de verdad (una línea = un hecho)
~/.local/share/nerivia/knowledge.schema.json  esquema JSON
```

- Se crean al primer uso con permisos `600` (solo el usuario dueño).
- Ruta alternativa para pruebas: `NERIVIA_CONOCIMIENTO=/ruta/knowledge.jsonl`.
- `blood run -- conocimiento ruta` muestra las rutas activas.

## Formato

Tipos de línea: `hecho`, `correccion` y `borrado`. Las correcciones y borrados
son líneas nuevas que apuntan al hecho original; el archivo nunca se reescribe
para cambiar una respuesta. La vista vigente (`Store.effective`) aplica las
correcciones en orden y oculta los hechos con tombstone.

Cada `hecho` tiene estos campos:

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | string | `k_001`, `k_002`, … correlativo |
| `kind` | const `"hecho"` | por ahora solo hechos |
| `question` | string | pregunta original del usuario |
| `question_norm` | string | pregunta normalizada (sin tildes ni signos) para buscar |
| `answer` | string | respuesta corta enseñada por el usuario |
| `source` | const `"usuario"` | origen explícito |
| `ts` | string | marca ISO-8601 local |
| `uses` | integer | reservado; **aún no se incrementa** |
| `confirmations` | integer | reservado; se guarda en `1` |
| `propietario` | const `"usuario_local"` | dueño del archivo |
| `write_mode` | const `"owner_only"` | solo escritura del dueño |

Las líneas `correccion` usan `target` (id del hecho), `field`
(`answer` o `question`), `value` (texto nuevo) y `revised_by: "usuario_local"`.
Las líneas `borrado` usan `target` y `revised_by: "usuario_local"`.

Validaciones en código: `write_mode`, `propietario`, `kind`, campos mínimos,
pregunta/respuesta no vacías en hechos, `target`/`field`/`value` en
correcciones y `revised_by: "usuario_local"` en correcciones y borrados.
`Store.find`, `listar` y `buscar` usan solo la vista vigente. Un hecho borrado
puede volver a enseñarse con un id nuevo. No hay todavía validación externa
completa contra el JSON Schema.

## Flujo «no sé → enséñame»

1. El usuario pregunta algo (por ejemplo, «¿Quién descubrió América?»).
2. La red de crisis se ejecuta **primero**; si el turno es de crisis, no se
   consulta conocimiento ni se ofrece una clase.
3. Si el núcleo no reconoce la pregunta como orden, memoria u opencode, o cae
   en la charla genérica sin regla propia, el chat busca en el conocimiento
   enseñado.
4. Si hay una entrada con la misma pregunta normalizada (o una similitud de
   coseno ≥ `0.82` sobre el vector hash), responde:
   `Segun me ensenaste: <respuesta>`.
5. Si no hay entrada y es una pregunta factual (no una pregunta social como
   «¿Cómo estás?»), responde `No lo se. ¿Me lo enseñas?` y deja la pregunta
   pendiente.
6. El siguiente mensaje se guarda como respuesta del hecho. Si el usuario dice
   «no lo sé», «da igual», «cancelar», «olvídalo» o similar, se descarta sin
   guardar.
7. La próxima vez, en el mismo chat o en un proceso nuevo, la respuesta se
   recupera desde `knowledge.jsonl`.

Si durante la espera de enseñanza llega una frase de crisis, la pregunta
pendiente se descarta y se responde con la red de seguridad.

## Comandos

```sh
blood run -- conocimiento listar
blood run -- conocimiento buscar "¿Quién descubrió América?"
blood run -- conocimiento ensenar "¿Quién descubrió América?" "Cristóbal Colón"
blood run -- conocimiento corregir k_001 --campo answer --valor "Cristóbal Colón"
blood run -- conocimiento corregir k_001 --campo question --valor "¿Quién llegó a América en 1492?"
blood run -- conocimiento borrar k_001
blood run -- conocimiento compactar --confirmar
blood run -- conocimiento ruta
```

`corregir` acepta `--campo answer` o `--campo question`; `borrar` anexa un
tombstone. Ambos rechazan ids inexistentes o ya borrados. El historial completo
sigue en `knowledge.jsonl`; para una eliminación física está
`nerivia olvidar --confirmar` o la frase «olvida lo que sabes de mí».

Desde el chat, inmediatamente después de una respuesta enseñada:

```text
tú> ¿Cuál es la capital de Francia?
nerivia> Segun me ensenaste: Lyon
tú> no es eso, es París
nerivia> Vale, lo corregi.
tú> ¿Cuál es la capital de Francia?
nerivia> Segun me ensenaste: París
tú> olvida eso
nerivia> Vale, lo olvide.
```

La corrección y el olvido concretos solo se aplican al último hecho respondido
en esa sesión (`last_knowledge`); si no hay uno reciente, Nerivia lo dice y no
inventa. La red de crisis se ejecuta antes y no modifica el hecho.

En el chat de terminal:

```sh
blood run -- chat "¿Quién descubrió América?"
# No lo se. ¿Me lo enseñas?
blood run -- chat "Cristóbal Colón"
# Vale, lo recordare: quien descubrio america = Cristóbal Colón
blood run -- chat "¿Quién descubrió América?"
# Segun me ensenaste: Cristóbal Colón
```

`NERIVIA_CONOCIMIENTO` permite aislar las pruebas sin tocar el archivo real.

## Pruebas

`src/knowledge.blood` cubre validación de campos, búsqueda exacta normalizada,
rechazo de preguntas lejanas, permisos `600`, esquema, no duplicación,
corrección de respuesta y pregunta, borrado lógico, rechazo de ids inválidos,
historial intacto y nueva enseñanza tras borrar. `src/chat.blood` cubre el
flujo completo, la pregunta factual que cae en charla, las preguntas sociales,
la cancelación, la prioridad de crisis durante una enseñanza pendiente y la
recuperación del hecho. `blood test` ejecuta todo junto (**121 pruebas**).

## Límites actuales

- Solo se enseñan **hechos** pregunta → respuesta; los alias de apps se
  guardan aparte en `profile.json` y los ejemplos de órdenes aún no existen.
- La corrección/olvido de un hecho concreto desde el chat solo aplica al
  último hecho enseñado respondido en la misma sesión; tras reiniciar hay que
  usar la CLI con el id o volver a preguntar. La compactación es manual
  (`conocimiento compactar --confirmar`) y descarta el historial de cambios.
- Si la misma pregunta vigente ya existe con otra respuesta, `ensenar` la
  rechaza; hay que corregirla con `conocimiento corregir`.
- `uses` no se incrementa y no hay olvido por antigüedad ni límite de tamaño.
- La búsqueda aproximada usa el vector hash de features; no comprende
  paráfrasis lejanas.
- La detección de «pregunta factual» es heurística (signo de pregunta o
  interrogativo inicial) con una lista corta de preguntas sociales excluidas.
- Solo está conectado al chat de terminal; la CLI `nucleo` no usa conocimiento
  enseñado y la maqueta HTML sigue simulando respuestas.
- Las respuestas enseñadas no se validan como verdad: Nerivia repite lo que el
  usuario local escribió y lo atribuye con «Segun me ensenaste».
