# Conocimiento enseñado de Nerivia (JSONL)

> **Estado:** prototipo funcional en Blood con pruebas. Guarda hechos
> pregunta → respuesta enseñados por el usuario en `knowledge.jsonl` con
> permisos `600`. El chat de terminal ya ejecuta el flujo «no sé → enséñame»;
> la corrección, el borrado y la enseñanza de órdenes todavía no existen. Los
> alias de apps viven en `profile.json` ([PERFIL.md](PERFIL.md)). La maqueta
> HTML no está conectada.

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

Cada línea es un objeto JSON con estos campos:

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

Validaciones en código: `write_mode`, `propietario`, `kind`, pregunta y
respuesta no vacías, `source` y `ts` mínimo. No hay todavía validación externa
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
blood run -- conocimiento ruta
```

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
rechazo de preguntas lejanas, permisos `600`, esquema y no duplicación.
`src/chat.blood` cubre el flujo completo, la pregunta factual que cae en charla,
las preguntas sociales, la cancelación, la prioridad de crisis durante una
enseñanza pendiente y la recuperación del hecho. `blood test` ejecuta todo
junto (**103 pruebas**).

## Límites actuales

- Solo se enseñan **hechos** pregunta → respuesta; los alias de apps se
  guardan aparte en `profile.json` y los ejemplos de órdenes aún no existen.
- No hay corrección, borrado ni historial append-only de cambios para
  conocimiento: si la misma pregunta ya existe con otra respuesta, se rechaza.
  Para cambiarla hoy hay que editar el archivo a mano.
- `uses` no se incrementa y no hay olvido por antigüedad ni límite de tamaño.
- La búsqueda aproximada usa el vector hash de features; no comprende
  paráfrasis lejanas.
- La detección de «pregunta factual» es heurística (signo de pregunta o
  interrogativo inicial) con una lista corta de preguntas sociales excluidas.
- Solo está conectado al chat de terminal; la CLI `nucleo` no usa conocimiento
  enseñado y la maqueta HTML sigue simulando respuestas.
- Las respuestas enseñadas no se validan como verdad: Nerivia repite lo que el
  usuario local escribió y lo atribuye con «Segun me ensenaste».
