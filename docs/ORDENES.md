# Órdenes enseñadas (`orders.jsonl`)

> **Estado:** prototipo funcional en Blood con pruebas. El usuario puede enseñar
> una frase nueva para una orden segura ya existente: abrir una aplicación o
> continuar. Se guarda en `orders.jsonl` con permisos `600` y se carga al
> iniciar el chat. **No ejecuta aplicaciones ni comandos de shell**: solo mapea
> la frase a una respuesta y a un slot de aplicación.

## Archivo

```text
~/.local/share/nerivia/orders.jsonl
```

- Una línea JSON por orden enseñada, append-only.
- Permisos `600`; esquema en `orders.schema.json`.
- Ruta alternativa para pruebas: `NERIVIA_ORDENES=/ruta/orders.jsonl`.
- `blood run -- ordenes ruta` muestra ambas rutas.

Campos:

| Campo | Descripción |
|---|---|
| `id` | `o_001`, `o_002`… |
| `phrase` / `phrase_norm` | frase original y normalizada (sin tildes ni signos) |
| `intent` | solo `abrir_app` o `continuar` |
| `app` | aplicación normalizada (vacía si `continuar`) |
| `source` | `usuario` |
| `ts` | fecha ISO-8601 |
| `propietario` / `write_mode` | `usuario_local` / `owner_only` |

Validación en código: intención en lista cerrada, aplicación obligatoria para
`abrir_app`, frase no vacía, fecha y permisos lógicos. Una misma frase
normalizada con la misma acción devuelve el mismo id; con otra acción se
rechaza hasta borrar el archivo o usar `olvidar --confirmar`.

## Cómo se enseña

En el chat:

```text
tú> Cuando te diga pon música, abre Spotify
nerivia> Vale, lo recordare: cuando digas "pon musica" abrire spotify.
tú> Pon música
nerivia> Vale, abriendo spotify.
```

También se acepta:

```text
tú> Cuando te diga dale, continúa
nerivia> Vale, lo recordare: cuando digas "dale" continuare.
tú> Dale
nerivia> Vale, continuaria con la ultima tarea.
```

La orden se guarda al momento (no hay paso pendiente) y se aplica también en
procesos posteriores. La red de crisis se ejecuta antes: una frase de crisis no
enseña nada. Frases como «cuando te diga X, ejecuta …» se rechazan porque solo
se permiten `abrir <app>` y `continuar`.

## Comandos

```sh
blood run -- ordenes listar
blood run -- ordenes buscar "Pon música"
blood run -- ordenes ensenar "pon música" "abrir Spotify"
blood run -- ordenes ensenar "dale" "continuar"
blood run -- ordenes ruta
```

## Límites actuales

- **No lanza aplicaciones por sí sola**: la respuesta es texto y el slot queda
  en el turno. El lanzador real vive aparte en `src/launcher.blood` y solo abre
  apps de `apps.json` con confirmación explícita ([APPS.md](APPS.md)).
- Solo se permiten dos acciones: `abrir_app` y `continuar`.
- La coincidencia es exacta por frase normalizada; no generaliza variantes ni
  acepta sinónimos.
- No hay corrección ni borrado individual de una orden desde el chat; se puede
  editar el archivo o usar «olvida lo que sabes de mí» /
  `nerivia olvidar --confirmar`, que vacía también `orders.jsonl`.
- `orders.jsonl` no se compacta ni poda por antigüedad todavía.

## Pruebas

`src/orders.blood` cubre validación, permisos `600`, no duplicación, búsqueda
normalizada y borrado total. `src/nucleo.blood` cubre la resolución de una orden
enseñada y su recarga; `src/chat.blood` cubre la enseñanza explícita, la
persistencia entre procesos, el rechazo de acciones no permitidas y la
prioridad de crisis. `blood test` ejecuta todo junto (**118 pruebas**).
