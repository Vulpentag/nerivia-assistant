# Memoria local de Nerivia (JSONL)

> **Estado:** prototipo funcional en Blood con pruebas. Persiste, corrige y
> borra con JSONL append-only y permisos `600`. La recuperación del núcleo
> (`nucleo.respond`) todavía usa la memoria episódica en RAM; la unión
> automática entre ambas está pendiente.

Formato elegido: **JSONL + JSON Schema**. No se usa un JSON monolítico ni un
formato binario nuevo. Si más adelante hace falta velocidad, SQLite será un
índice reconstruible desde el JSONL, no un reemplazo.

## Archivos

```text
~/.local/share/nerivia/memoria.jsonl        fuente de verdad (una línea = un registro)
~/.local/share/nerivia/memoria.schema.json  esquema JSON
```

- Se crean al primer uso con permisos `600` (solo el usuario dueño).
- Para pruebas o una ruta distinta: variable `NERIVIA_MEMORIA=/ruta/memoria.jsonl`.
- `blood run -- memoria ruta` muestra las rutas activas.

## Registros

Tipos: `episodio`, `hecho`, `peso_aprendido`, `correccion`, `borrado`.

Campos obligatorios: `id`, `tipo`, `timestamp` (ISO-8601), `version` (≥ 1),
`propietario` (`usuario_local`) y `write_mode` (`owner_only`). El código
rechaza escribir si `write_mode != "owner_only"`, si el propietario no es
`usuario_local` o si faltan campos mínimos.

Ejemplo real de línea de hecho:

```json
{"id":"hecho_001","tipo":"hecho","timestamp":"2027-01-01T10:05:00-03:00","texto":"","intencion":"","app":"","confianza":0.99,"importancia":1.0,"clave":"navegador_preferido","valor":"firefox","fuente":"usuario_enseno","tags":[],"version":1,"propietario":"usuario_local","write_mode":"owner_only","apunta_a":"","campo":"","valor_anterior":"","valor_nuevo":"","revised_by":"usuario_local"}
```

Ejemplo de corrección (línea nueva, no sobrescribe la anterior):

```json
{"id":"correccion_001","tipo":"correccion","timestamp":"2027-01-01T11:00:00-03:00","apunta_a":"hecho_001","campo":"valor","valor_anterior":"firefox","valor_nuevo":"librewolf","revised_by":"usuario_local","version":1,"propietario":"usuario_local","write_mode":"owner_only"}
```

## Quién puede modificar

- **Sistema de archivos:** archivos con modo `600`; cada escritura es atómica
  (archivo temporal + reemplazo) y mantiene el modo `600`.
- **Código:** Nerivia puede **añadir** registros nuevos; **corregir** y
  **borrar** solo se hace con comandos explícitos del usuario local.
- **Correcciones append-only:** el original permanece en el archivo; se añade
  una línea `correccion` que apunta al `id`. `listar` y `buscar` muestran el
  valor vigente sin tocar el archivo.
- **Borrado lógico:** se añade una línea `borrado` que apunta al `id`; el
  registro deja de aparecer en `listar`/`buscar`, pero el historial queda.
- **`exportar`** devuelve el JSONL crudo, con originales, correcciones y
  borrados.

## Comandos

```sh
blood run -- memoria listar
blood run -- memoria buscar "firefox"
blood run -- memoria hecho "navegador_preferido" "firefox"
blood run -- memoria episodio "Abre Firefox, por favor" abrir_app firefox
blood run -- memoria corregir hecho_001 --campo valor --valor librewolf
blood run -- memoria borrar hecho_002
blood run -- memoria exportar
blood run -- memoria ruta
```

Campos corregibles: `valor`, `clave`, `texto`, `app`, `intencion`, `fuente`.
Un registro borrado no se puede corregir; un `id` inexistente o un campo
desconocido devuelven error sin escribir nada.

## Límites actuales

- El núcleo (`blood run -- nucleo`) sigue registrando episodios solo en RAM.
- No hay todavía migración automática de la RAM al JSONL ni carga del JSONL
  al arrancar el núcleo.
- No existe aún perfil (`profile.json`) ni conocimiento enseñado
  (`knowledge.jsonl`).
- La validación en código cubre campos mínimos y reglas de escritura; la
  validación completa contra el JSON Schema con una herramienta externa aún
  no forma parte de `blood test`.
- `memoria.schema.json` permite `additionalProperties: false`; los registros
  escritos por Blood incluyen todos los campos definidos con valores vacíos o
  por defecto.

## Pruebas

`src/memoria_disco_tests.blood` cubre archivo real, permisos `600`, append sin
sobrescritura, corrección de campo, borrado lógico, rechazo de `write_mode`
inválido y búsqueda normalizada. `blood test` ejecuta estas pruebas junto al
resto del proyecto.
