# Guía para agentes que continúen Nerivia

Este archivo es el punto de entrada para otro modelo o una sesión nueva. Antes
de tocar código:

1. Lee `docs/PARA-IA.md` (estado operativo y reglas).
2. Lee `docs/PROGRESO.md` (tabla vigente, hecho, en curso y siguiente paso).
3. Lee el documento del módulo que vayas a tocar:
   - `docs/NUCLEO.md` — núcleo probabilístico en Blood.
   - `docs/MEMORIA.md` — `memoria.jsonl`.
   - `docs/CONOCIMIENTO.md` — «no sé → enséñame», `knowledge.jsonl`.
   - `docs/PERFIL.md` — alias de apps, `profile.json`.
  - `docs/ORDENES.md` — órdenes enseñadas, `orders.jsonl`.
  - `docs/APPS.md` — lanzador con lista cerrada, `apps.json`.
   - `docs/CHAT-UI.md` — chat de terminal y maqueta HTML.
   - `docs/DISENO.md` — diseño completo y límites.
4. Revisa `git status`, `git log --oneline -5` y el último commit en
   `origin/main` antes de editar.

## Reglas que no se negocian

- Todo es local: sin nube, sin LLM, sin GPU. El núcleo real está en Blood
  (`~/.blood/bin/blood`, v0.0.27).
- No inventar ni presentar como probado lo que solo está diseñado. Si algo no
  se probó con hardware o corpus real, dilo en la documentación.
- La red de crisis (`src/crisis.blood`) se ejecuta antes que ELIZA, memoria o
  conocimiento. Los turnos de crisis no se guardan. Requiere revisión con
  formación en salud mental antes de publicar.
- Privacidad: archivos locales con permisos `600`; memoria y conocimiento son
  append-only; correcciones y borrados son líneas nuevas; «olvida lo que sabes
  de mí» pide confirmación y borra físicamente memoria, conocimiento y perfil.
- No tocar `assets/svg/banner.svg`. No incluir equipo personal ni el proyecto
  Redmi 9A. La tabla de `docs/PROGRESO.md` es la fuente vigente; `progress.svg`
  es una instantánea que debe actualizarse cuando cambie la tabla.
- Paleta y estética: crema `#F7F3E8`, tinta `#1F1D1B`, acento `#B5533C`; sin
  degradados, brillos, 3D, robots, cerebros ni ondas genéricas.
- No añadir avisos nuevos evitables de `blood lint`; los avisos conocidos son
  de exports sin cablear y clones innecesarios.

## Flujo de trabajo

Para cada bloque:

```sh
cd ~/nerivia
blood check
blood test
blood lint        # revisar solo avisos nuevos
git diff --check
git add <archivos>
git commit -m "feat(...): ..."
git push origin main
git log --oneline -1
```

- Un bloque = un tema, con pruebas en Blood y documentación actualizada en el
  mismo commit.
- No dejar cambios sin commitear si se acerca el límite de tokens.
- Si un bloque queda a medias, deja el repo compilando (`blood check` OK) y
  anota el estado exacto en `docs/PARA-IA.md` y `docs/PROGRESO.md` antes de
  terminar.
- Los tests que necesitan archivos usan `std.r#test.TempDir` y variables de
  entorno `NERIVIA_MEMORIA`, `NERIVIA_CONOCIMIENTO`, `NERIVIA_PERFIL`.

## Estado al 1 de enero de 2027

- `blood check` OK y `blood test` **121/121**.
- Último bloque subido: registro auditable de acciones (`src/audit.blood`,
  `audit.jsonl`, CLI `nerivia auditoria`), sobre la búsqueda por similitud en
  disco, el servicio systemd de usuario, la plantilla de CI, la poda
  determinista, las órdenes seguras y el lanzador con lista cerrada
  (`apps.json`).
- Módulos Blood del prototipo: `features`, `classifier`, `intents`, `router`,
  `reflection`, `memoria`, `memoria_disco`, `crisis`, `knowledge`, `profile`,
  `orders`, `launcher`, `nucleo`, `chat`, además de los previos de
  voz/wake/NLG/opencode/config.
- La CLI conecta el chat a `memoria.jsonl`, `knowledge.jsonl`,
  `profile.json`, `orders.jsonl`, `apps.json` y `audit.jsonl`; el flujo
  «no sé → enséñame», los alias y las órdenes funcionan entre procesos. El
  lanzador solo abre apps de la lista cerrada, pide confirmación `sí/no` y
  registra el resultado en auditoría; no hay conexión del núcleo con voz ni
  resolución de `.desktop`.

## Próximos pasos seguros, en orden

1. **Release v0.1 (config TOML, logs estables)** o ampliar auditoría a
   futuras acciones (OpenCode). El servicio systemd, el lanzador de apps, las
   órdenes, la poda explícita, la compactación, la búsqueda por similitud y la
   auditoría de acciones ya existen; el CI está preparado pero bloqueado por el
   scope `workflow` del token.
2. **Voz**: seguir solo lo que no dependa de micrófono; la validación real de
   negativas, «hey neri» y captura de orden tras wake está bloqueada por
   hardware/entorno. No presentar como probado lo que no se escuchó en vivo.

## Bloqueos conocidos

- La barra de lenguajes de GitHub no muestra Blood porque Linguist aún no
  reconoce `.blood`; la PR `github-linguist/linguist#8427` está abierta.
- La validación de voz real requiere micrófono con señal (el interno del Acer
  no capta; se usan audífonos con cable).
- No hay `jsonschema` instalado para validar externamente contra los esquemas;
  la validación actual es estructural en código.
- El token de `gh` no tiene scope `workflow`: GitHub rechaza crear/actualizar
  `.github/workflows/*.yml`. La plantilla está en `docs/ci-workflow.yml`; para
  activarla hace falta `gh auth refresh -s workflow` (interactivo) o crear el
  archivo desde la web.
