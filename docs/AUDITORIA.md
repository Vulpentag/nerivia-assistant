# Registro auditable de acciones (`audit.jsonl`)

> **Estado:** prototipo funcional en Blood con pruebas. Registra acciones
> externas (hoy: lanzar una app de la lista cerrada) con su resultado. No
> guarda conversaciones ni frases de crisis.

## Archivo

```text
~/.local/share/nerivia/audit.jsonl
~/.local/share/nerivia/audit.schema.json
```

- Permisos `600`; escritura atómica, append-only.
- Ruta alternativa para pruebas: `NERIVIA_AUDITORIA=/ruta/audit.jsonl`.
- `blood run -- auditoria ruta` muestra la ruta.

## Qué se registra

Cada línea es un objeto JSON con:

- `id` (`a_001`, ...), `ts` (ISO-8601), `accion` (`abrir_app`), `app`
  (id normalizado), `estado` (`ok`, `error`, `denegada`), `detalle` corto
  (por ejemplo `pid 123` o `usuario no confirmo`), `origen` (`chat` o `cli`),
  `propietario` y `write_mode`.

No se registra el texto libre del usuario, ni argumentos arbitrarios, ni
contenido de crisis.

## Dónde se genera

- En el chat, al confirmar o negar un lanzamiento pendiente: `ok` si el
  proceso se lanzó, `error` si falló, `denegada` si el usuario respondió algo
  distinto de `sí`. Si una crisis cancela la confirmación pendiente, no se
  registra ninguna acción.
- En la CLI, `nerivia apps abrir <id> --confirmar` registra `ok` o `error`.

## Comandos

```sh
blood run -- auditoria listar
blood run -- auditoria buscar firefox
blood run -- auditoria ruta
```

## Olvido

`nerivia olvidar --confirmar` y la frase «olvida lo que sabes de mí» en el
chat (con confirmación) vacían también `audit.jsonl` físicamente. No hay
edición ni borrado selectivo desde el chat.

## Límites

- Registro local y legible; no hay firma criptográfica ni índice SQLite.
- Solo cubre acciones externas ya implementadas (lanzador de apps). Cuando
  exista puente con OpenCode u otras acciones, deben registrarse aquí con el
  mismo criterio.
- La búsqueda es por subcadena normalizada, no semántica.
