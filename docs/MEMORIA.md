# Memoria local de Nerivia (JSONL)

> **Estado:** prototipo funcional en Blood con pruebas. Persiste, corrige y
> borra con JSONL append-only y permisos `600`. El núcleo ya se conecta desde
> la CLI (`nerivia nucleo` y `nerivia chat`): carga los registros vigentes para
> recordar hechos/episodios y guarda cada turno normal como episodio. Los
> turnos de crisis no se guardan.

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
blood run -- memoria buscar "firefoks"   # si no hay coincidencia exacta, prueba similitud
blood run -- memoria hecho "navegador_preferido" "firefox"
blood run -- memoria episodio "Abre Firefox, por favor" abrir_app firefox
blood run -- memoria corregir hecho_001 --campo valor --valor librewolf
blood run -- memoria borrar hecho_002
blood run -- memoria compactar 100 --confirmar
blood run -- memoria exportar
blood run -- memoria ruta
```

Campos corregibles: `valor`, `clave`, `texto`, `app`, `intencion`, `fuente`.
Un registro borrado no se puede corregir; un `id` inexistente o un campo
desconocido devuelven error sin escribir nada.

`compactar <max_episodios> --confirmar` es una compactación explícita: reescribe
`memoria.jsonl` de forma atómica con permisos `600`, conserva todos los hechos,
pesos, correcciones y borrados, y descarta solo los episodios más antiguos
hasta dejar los últimos `max_episodios`. Los ids nuevos usan el sufijo máximo
existente + 1, así que no colisionan después de compactar. Sin `--confirmar`
solo muestra el aviso.

## Cómo se conecta al núcleo

- `Nucleo.connect(store)` carga en `notes` los registros vigentes
  (`Store.effective()`); las correcciones y borrados se aplican en esa carga.
- La CLI `blood run -- nucleo "<frase>"` y `blood run -- chat ...` conectan el
  almacén por defecto (o `NERIVIA_MEMORIA`) antes de responder.
- Cada turno normal se guarda como `episodio` con `timestamp` ISO local,
  `intencion`, `app`, `experto` como confianza y `experto` en `tags`.
- Al preguntar por algo, primero se busca en la memoria de trabajo RAM
  (coseno × recencia × importancia); si no hay coincidencia, se busca en los
  registros persistidos por palabras útiles (sin stopwords).
- `blood run -- nucleo` muestra `guardado: ep_00N` cuando anexa el episodio.
- Los turnos atendidos por la red de crisis no se persisten.

## Límites actuales

- El perfil (`profile.json`) y los alias de apps viven en un archivo aparte
  ([PERFIL.md](PERFIL.md)); el conocimiento enseñado de hechos vive en
  `knowledge.jsonl` ([CONOCIMIENTO.md](CONOCIMIENTO.md)) y las órdenes seguras
  en `orders.jsonl` ([ORDENES.md](ORDENES.md)); la lista cerrada de apps para
  lanzar vive en `apps.json` ([APPS.md](APPS.md)), que no es memoria aprendida
  y no se borra al olvidar.
- Hay dos mecanismos explícitos de olvido de episodios:
  - `nerivia memoria compactar N --confirmar` conserva solo los últimos `N`
    episodios.
  - `nerivia memoria podar [--dias N] [--importancia-min X] [--max N]
    [--confirmar]` aplica una política determinista: descarta episodios con
    más de `N` días (90 por defecto) **y** `importancia < X` (0,5 por
    defecto), y luego recorta los episodios más antiguos hasta `--max` (5000
    por defecto). Sin `--confirmar` solo muestra cuántos se descartarían. Una
    fecha inválida nunca se poda por antigüedad (se conserva). Conserva
    siempre hechos, pesos, correcciones y borrados, y reescribe de forma
    atómica con permisos `600`.
- La poda no se ejecuta en segundo plano ni al iniciar el chat: borrar datos
  exige un comando explícito del usuario. Las correcciones y borrados
  individuales siguen siendo lógicos (tombstone) hasta usar
  `olvidar --confirmar` (borrado físico total).
- La búsqueda en disco (`nerivia memoria buscar`) intenta primero
  subcadena/palabras normalizadas y, si no hay resultados, prueba similitud
  coseno del vector hash (`SEMANTIC_MIN = 0.42`, hasta 5 resultados). El
  núcleo también usa ese respaldo sobre sus notas usando solo palabras útiles
  (sin stopwords). Es similitud lexical (palabras, bigramas y trigramas), no
  comprensión semántica real; no hay todavía índice SQLite ni carga incremental
  en sesiones largas (los recuerdos se cargan al conectar).
- Las preguntas de memoria también se guardan como episodios; pueden aparecer
  en búsquedas posteriores si contienen la palabra buscada.
- La validación en código cubre campos mínimos y reglas de escritura; la
  validación completa contra el JSON Schema con una herramienta externa aún
  no forma parte de `blood test`.
- `memoria.schema.json` permite `additionalProperties: false`; los registros
  escritos por Blood incluyen todos los campos definidos con valores vacíos o
  por defecto.

## Pruebas

`src/memoria_disco_tests.blood` cubre archivo real, permisos `600`, append sin
sobrescritura, corrección de campo, borrado lógico, rechazo de `write_mode`
inválido y búsqueda normalizada. `src/nucleo.blood` y `src/chat.blood` añaden
pruebas de conexión: recuperar un hecho persistido, guardar episodios con ids
correlativos, no guardar crisis y recordar un episodio tras reiniciar la
sesión. `src/memoria_disco.blood` cubre la compactación de episodios, la
conservación de hechos, permisos `600` e ids únicos tras compactar. `blood test`
ejecuta todo junto (**120 pruebas**), incluyendo `src/knowledge.blood`,
`src/profile.blood` y los flujos de enseñanza y alias en `src/chat.blood`.
