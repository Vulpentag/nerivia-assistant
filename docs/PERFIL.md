# Perfil local de Nerivia (`profile.json`)

> **Estado:** prototipo funcional en Blood con pruebas. Guarda alias de
> aplicaciones enseñados por el usuario en `profile.json` con permisos `600` y
> escritura atómica. El chat de terminal ya pregunta «¿Qué aplicación es?» y
> resuelve el alias después. **No hay lanzador real de aplicaciones todavía**:
> el alias solo cambia la respuesta y el slot de la orden.

`profile.json` guarda lo que Nerivia aprende sobre el usuario local: por ahora,
alias de aplicaciones. Las preferencias y sesiones están reservadas en el
formato, pero aún no se usan. El archivo es legible y se puede borrar o editar
a mano; si está roto o no pasa la validación, el código usa un perfil vacío en
memoria sin sobrescribirlo.

## Archivo

```text
~/.local/share/nerivia/profile.json
```

- Se crea al primer uso con permisos `600` (solo el usuario dueño).
- Ruta alternativa para pruebas: `NERIVIA_PERFIL=/ruta/profile.json`.
- `blood run -- perfil ruta` muestra la ruta activa.

Ejemplo:

```json
{
  "schema": 1,
  "propietario": "usuario_local",
  "write_mode": "owner_only",
  "aliases": {
    "visual": {
      "app": "firefox",
      "display": "Firefox",
      "confirmed": 1,
      "learned_at": "2027-01-01T15:54:58-03:00"
    }
  },
  "preferences": {}
}
```

Campos:

| Campo | Descripción |
|---|---|
| `schema` | versión del formato (≥ 1) |
| `propietario` | siempre `usuario_local` |
| `write_mode` | siempre `owner_only` |
| `aliases` | mapa alias normalizado → `{app, display, confirmed, learned_at}` |
| `preferences` | mapa reservado; aún sin uso |

Validación en código: `write_mode`, `propietario`, `schema`, alias no vacío,
aplicación no vacía y fecha presente. No hay archivo JSON Schema separado para
el perfil.

## Flujo de alias

1. El usuario pide abrir una app que no está en la lista conocida:
   `Abre el visual`.
2. El núcleo responde que no reconoce la aplicación. El chat extrae el nombre
   (`visual`) y busca en `profile.json`.
3. Si el alias no existe, pregunta `No conozco "visual". ¿Que aplicacion es?`
   y deja el alias pendiente.
4. El siguiente mensaje se guarda como aplicación destino (`Firefox`). Si el
   usuario cancela (`no lo sé`, `da igual`, `cancelar`, `olvídalo`…), no se
   guarda nada.
5. Si llega una frase de crisis mientras se espera el alias, la red de crisis
   tiene prioridad y se descarta lo pendiente.
6. La respuesta es `Vale, lo recordare. Abriendo firefox.` y, en turnos
   posteriores, `Abre el visual` responde `Vale, abriendo firefox.` aunque sea
   en otro proceso.
7. Repetir el alias incrementa `confirmed` y actualiza la aplicación.

Frases admitidas para extraer el alias: `abre/abrir`, `lanza/lanzar`,
`inicia/iniciar`, `ejecuta/ejecutar`, `arranca/arrancar`, con artículo
opcional (`el`, `la`, `un`, `una`, `mi`…) y wake opcional (`oye/hola/hey neri`).

## Comandos

```sh
blood run -- perfil mostrar
blood run -- perfil alias visual firefox
blood run -- perfil borrar visual
blood run -- perfil ruta
```

En el chat de terminal:

```sh
blood run -- chat "Abre el visual"
# No conozco "visual". ¿Que aplicacion es?
blood run -- chat "Firefox"
# Vale, lo recordare. Abriendo firefox.
blood run -- chat "Abre el visual"
# Vale, abriendo firefox.
```

## Pruebas

`src/profile.blood` cubre validación, creación con permisos `600`, guardado y
lectura, incremento de confirmaciones, actualización, búsqueda normalizada,
borrado y rechazo de perfil inválido. `src/chat.blood` cubre el flujo completo,
la persistencia entre reinicios, la cancelación y la prioridad de crisis.
`blood test` ejecuta todo junto (**121 pruebas**).

## Límites actuales

- **No ejecuta aplicaciones reales**: el alias solo resuelve el nombre y la
  respuesta; el lanzador seguro sigue pendiente.
- Los alias apuntan a un texto normalizado cualquiera, no a un catálogo
  cerrado de apps; no hay confirmación adicional ni validación de app_id real.
- Solo se aprende un alias cuando el núcleo marca la orden como «app
  desconocida». Si la frase cae en otra clase, no se ofrece alias.
- No hay alias compuestos por varias palabras como clave más allá de la
  normalización (`el visual` se guarda como `visual`).
- `preferences` y `sessions` están reservadas; no hay perfil de estilo,
  preferencias de tono ni sesiones de OpenCode.
- «Olvida lo que sabes de mí» (chat o `nerivia olvidar --confirmar`) deja el
  perfil vacío, sin alias (y también vacía `orders.jsonl`); también se puede
  borrar un alias con `perfil borrar` o el archivo completo a mano.
- La CLI `perfil` no imprime un resumen legible campo por campo: `mostrar`
  imprime el JSON y el número de alias.
