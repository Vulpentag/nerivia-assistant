<p align="center">
  <img src="assets/svg/banner.svg" alt="Nerivia. Un camino que se hace contigo." width="100%">
</p>

<p align="center">
  <img src="assets/svg/sellos.svg" alt="Sellos del proyecto Nerivia" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licencia MIT" src="https://img.shields.io/badge/Licencia-MIT-22c55e?style=for-the-badge"></a>
  <img alt="Linux" src="https://img.shields.io/badge/Sistema-Linux-0ea5e9?style=for-the-badge&logo=linux&logoColor=white">
  <img alt="Blood" src="https://img.shields.io/badge/Hecha%20en-Blood-8b5cf6?style=for-the-badge">
  <img alt="Sin LLM ni GPU" src="https://img.shields.io/badge/Camino%20cr%C3%ADtico-Sin%20LLM%20%C2%B7%20Sin%20GPU-f97316?style=for-the-badge">
</p>

# Nerivia

> *Un camino que se hace contigo.*

Nerivia es una asistente de voz **local para Linux**, escrita en
[Blood](https://github.com/anomalyco/blood). No es un modelo de lenguaje ni
una persona: es un núcleo determinista de órdenes y respuestas que se
vuelve más útil con **algoritmos clásicos** —Naive Bayes, muestreo de
Thompson, similitud por coseno, ELIZA— para entender, recordar y aprender
de ti.

Todo ocurre en tu equipo: **sin nube, sin LLM y sin GPU en el camino
crítico**. Lo que aprende se queda en local, se puede revisar, corregir y
borrar.

<p align="center">
  <img src="assets/svg/nombre.svg" alt="El nombre Nerivia" width="100%">
</p>

<p align="center">
  <img src="assets/svg/separador.svg" alt="" width="100%">
</p>

## Estado real

<p align="center">
  <img src="assets/svg/estado-pruebas.svg" alt="Estado real de las pruebas" width="100%">
</p>

<p align="center">
  <img src="assets/svg/progress.svg" alt="Progreso del proyecto Nerivia por área (la tabla vigente está en docs/PROGRESO.md)" width="100%">
</p>

| ✅ Hecho | 🟡 En curso | ⬜ Pensado |
|---|---|---|
| **Fase 0:** núcleo Blood, instalador, documentación, repo público y servicio systemd de usuario (CI preparado, pendiente de scope `workflow`). | **Prototipo de voz** (wake y TTS en vivo; faltan negativas y capturar la orden) y **prototipo de núcleo** (features, Bayes, router, ELIZA, crisis, memoria JSONL con poda/búsqueda, conocimiento, alias, órdenes, lanzador con lista cerrada y auditoría de acciones). | **Conectar el lanzador con voz, release v0.1 (config TOML/logs) y ampliar auditoría a nuevas acciones.** |

**Hoy, con honestidad:**

- 🎙️ **Wake por voz:** respondió en vivo a **«Oye Neri»** (3/3). **«Hola
  Neri»** y **«Hey Neri»** funcionan por texto y están en pruebas con voz
  real. «Neri» a secas nunca despierta.
- 🧩 **Núcleo en Blood:** intenciones, respuestas, wake y voz. `blood
  check` y `blood test` en verde.
- 🧠 **Prototipo de núcleo en Blood:** features con hash, Naive Bayes online,
  router de especialistas, charla reflexiva, red de seguridad de crisis y
  memoria episódica en RAM, con conexión al JSONL desde la CLI. Es verde y
  honesto: faltan pesos aprendidos e integración con voz (ver
  [docs/NUCLEO.md](docs/NUCLEO.md)).
- 🗃️ **Memoria persistente JSONL:** `memoria.jsonl` + `memoria.schema.json`
  con permisos `600`, correcciones y borrado append-only, y comandos
  explícitos de usuario (`memoria listar|buscar|hecho|corregir|borrar`). El
  núcleo y el chat de CLI ya la conectan: recuerdan hechos/episodios, guardan
  cada turno normal salvo crisis y buscan en disco con respaldo por similitud
  coseno (ver [docs/MEMORIA.md](docs/MEMORIA.md)).
- 📚 **Conocimiento enseñado (`knowledge.jsonl`):** cuando Nerivia no sabe una
  pregunta factual dice «No lo sé. ¿Me lo enseñas?» y guarda la respuesta con
  permisos `600`; la recupera después en el chat. Se corrige y borra con
  líneas nuevas desde `nerivia conocimiento` o desde el chat («no es eso, es
  X», «olvida eso»). «Olvida lo que sabes de mí» pide confirmación y borra
  memoria, conocimiento y perfil de forma permanente (ver
  [docs/CONOCIMIENTO.md](docs/CONOCIMIENTO.md)).
- 👤 **Perfil y alias de apps (`profile.json`):** si pides abrir una app con un
  nombre desconocido, pregunta «¿Qué aplicación es?», guarda el alias con
  permisos `600` y lo resuelve en turnos posteriores. Aún no lanza apps reales
  (ver [docs/PERFIL.md](docs/PERFIL.md)).
- 🗣️ **Órdenes enseñadas (`orders.jsonl`):** «Cuando te diga pon música, abre
  Spotify» guarda la frase y la resuelve después; solo permite abrir una app o
  continuar (ver [docs/ORDENES.md](docs/ORDENES.md)).
- 🚀 **Lanzador de apps con lista cerrada (`apps.json`):** «Abre Firefox»
  pregunta `¿Confirmas? (si/no)` y solo lanza si la app está en la lista
  configurada, sin shell y con binarios permitidos; CLI
  `nerivia apps listar|agregar|quitar|abrir` (ver [docs/APPS.md](docs/APPS.md)).
- 💬 **Chat de terminal en Blood y maqueta gráfica:** `nerivia chat` mantiene
  historial, comandos locales, memoria JSONL y flujo de enseñanza;
  `prototipo/chat/index.html` valida la interfaz visual del chat sin red (ver
  [docs/CHAT-UI.md](docs/CHAT-UI.md)).
- 🎛️ **Experimento gestual:** documentado y aislado, apagado por defecto.

La guía de avance para continuar el proyecto está en
**[docs/PROGRESO.md](docs/PROGRESO.md)**.

## Inicio rápido

Linux con PipeWire (`pw-record` / `pw-play`) y herramientas de compilación
(`curl`, `unzip`, `clang`). El instalador **no usa `sudo`**:

```sh
git clone https://github.com/Vulpentag/nerivia-assistant.git
cd nerivia
./scripts/setup-tools.sh   # Blood, uv, Python 3.12, dependencias y modelos
export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"
blood check && blood test
```

Las herramientas y los modelos se instalan fuera del repo, en
`~/.local/share/nerivia/`. El núcleo no necesita micrófono ni red:

```sh
blood run -- parse "Oye Neri, abre la calculadora"
# intent: abrir_app · slot app: calculadora

blood run -- wake "Oye Neri"    # -> wake: oye neri / respuesta: ¿Sí? Dime.
blood run -- wake "Oye nada"    # -> sin wake
blood run -- say abrir_ok Firefox   # -> Hecho, abro Firefox.
blood run -- nucleo "Abre Firefox, por favor"   # -> probabilidades y respuesta

blood run -- memoria hecho "navegador_preferido" "firefox"
blood run -- memoria listar

blood run -- chat "Abre Firefox, por favor"
xdg-open prototipo/chat/index.html   # maqueta visual del chat
```

## Hablar con Nerivia

```sh
blood run -- mic          # mide 3 s de micrófono (RMS y pico en dBFS)
blood run -- diagnose     # niveles, Vosk y Whisper en unos segundos
blood run -- run          # escucha y responde a «Oye Neri» y a las variantes
```

El recorrido de una frase: PipeWire captura → **Vosk** propone un candidato
de wake → **Whisper tiny** lo verifica → **Blood decide** → **Piper** habla
la respuesta. Al terminar, limpia el búfer para no despertarse con su
propia voz.

> [!TIP]
> Si el micrófono interno no capta bien, usa el de unos audífonos con
> cable y revisa la fuente activa en PipeWire. Detalles en
> [docs/PROTOTIPO-VOZ.md](docs/PROTOTIPO-VOZ.md).

## Cómo funciona

<p align="center">
  <img src="assets/svg/arquitectura.svg" alt="Arquitectura del sistema Nerivia" width="100%">
</p>

```mermaid
flowchart LR
  A["🎙️ Micrófono<br/>PipeWire"] --> B["Vosk<br/>candidato de wake"]
  B --> C["Whisper tiny<br/>verificación"]
  C --> D["Blood<br/>wake + NLG"]
  D --> E["Piper + pw-play<br/>voz de respuesta"]
  D -. "próximas fases" .-> F["Memoria y conocimiento<br/>local"]
  D -.-> G["Acciones seguras<br/>lista cerrada"]
```

- **Dos etapas de wake:** Vosk propone con gramática restringida; Whisper
  verifica la ventana reciente para que «Oye, abre…» no despierte a Nerivia.
- **La decisión vuelve a Blood:** los helpers de audio solo convierten
  voz → texto y texto → voz (Piper es GPL-3.0 y no se enlaza su código).
- **Sin LLM en el camino crítico:** plantillas y gramática ponderada;
  lo probabilístico —cuando se integre— desambigua, recuerda y adapta.

<p align="center">
  <a href="https://blood-lang.org">
    <img src="assets/blood.svg" alt="Blood" width="230">
  </a>
  <br>
  <sub><em>Hecha en <a href="https://blood-lang.org">Blood</a>: un lenguaje
  compilado, rápido y open source.</em></sub>
</p>

## 🌱 Filosofía

<p align="center">
  <img src="assets/svg/filosofia.svg" alt="Filosofía del proyecto Nerivia" width="100%">
</p>

Nerivia no llega sabiéndolo todo: aprende de lo que le enseñas, de lo que
valoras y de tus hábitos. **No es una persona, ni un modelo de lenguaje, ni
una terapeuta.** Si no sabe, lo dice y pregunta. Filosofía completa en
[docs/FILOSOFIA.md](docs/FILOSOFIA.md).

### Aprendizaje y memoria (prototipo)

Sus ideas: el **mono con editor** (proponer, seleccionar, recordar),
**ELIZA** (reflejar sin fingir comprensión), Turing y la habitación china.
Hoy hay un **prototipo verde en Blood**: features, Naive Bayes online, router
de especialistas, charla reflexiva y memoria episódica en RAM, documentado en
[docs/NUCLEO.md](docs/NUCLEO.md). El diseño completo —persistencia local,
hechos enseñados, pesos que aprenden y «no sé → enséñame»— está en
[docs/DISENO.md](docs/DISENO.md); el boceto Python sigue como referencia.

<p align="center">
  <img src="assets/svg/mono-editor.svg" alt="El mono con editor: proponer, seleccionar y recordar" width="100%">
</p>

<p align="center">
  <img src="assets/svg/aprendizaje.svg" alt="Aprendizaje con muestreo de Thompson" width="100%">
</p>

<p align="center">
  <img src="assets/svg/voz-aprendizaje.svg" alt="Voz y aprendizaje" width="100%">
</p>

<p align="center">
  <img src="assets/svg/memoria-baul.svg" alt="Memoria local y baúl de conocimiento" width="100%">
</p>

## 🔐 Privacidad y límites

<p align="center">
  <img src="assets/svg/seguridad.svg" alt="Seguridad, límites y cuidados" width="100%">
</p>

- **Local por diseño:** sin red, sin nube, sin LLM y sin GPU en el camino crítico.
- **Audio:** no se guardan grabaciones del micrófono; la ventana vive en
  memoria y el WAV de respuesta es temporal.
- **Seguridad:** sin shell arbitraria por voz. El puente con OpenCode
  construye `opencode run --format json` **sin `--auto`**
  (ver [docs/PARA-IA.md](docs/PARA-IA.md)).
- **Honestidad:** no finge ser humana; si no sabe, lo dice.
- **Crisis:** la red de seguridad del prototipo es una lista de
  expresiones y necesita revisión por alguien con formación en salud
  mental y confirmar los teléfonos del país.

## 🎛️ Configuración

Voz y tono se ajustan sin tocar el núcleo. Archivo:
`~/.config/nerivia/config.json` (`$NERIVIA_CONFIG` para otra ruta).

```sh
blood run -- config show                      # ver la configuración actual
blood run -- config set personality cercana   # serena | breve | cercana | juguetona
blood run -- config get speed                 # 0.5–2.0
```

| Clave | Valores |
|---|---|
| `voice` | `es_ES-sharvard-medium.onnx` (def.), `es_ES-davefx-medium.onnx` |
| `personality` | `serena`, `breve`, `cercana`, `juguetona` — cambia el **tono**, nunca la honestidad |
| `speed` | `0.5` a `2.0` |
| `verify_model` | `tiny` (def.), `base`, `small` |

Y para dictarle a OpenCode con sesión propia:

```sh
blood run -- opencode "explica este error de compilación"
```

## 📁 Estructura del repo

```text
.
├── main.blood               CLI: parse · say · wake · config · opencode · mic · run · diagnose
├── package.blood            paquete nerivia
├── src/                     núcleo Blood (intents, nlg, wake, voz, config, opencode, model_opt)
├── tools/                   helper de voz Python, pruebas y grabador
├── prototipo/               boceto Python (ELIZA, crisis, Thompson) y chat/ (maqueta gráfica)
├── scripts/setup-tools.sh   instalación sin sudo de herramientas y modelos
├── scripts/install-service.sh  unidad systemd de usuario (y --uninstall)
├── docs/ci-workflow.yml     plantilla de CI (copiar a .github/workflows/)
├── assets/
│   ├── blood.svg            logo de Blood
│   └── svg/                 15 gráficos del proyecto (banner, progreso, filosofía…)
├── docs/                    PROGRESO · FILOSOFIA · DISENO · MATEMATICAS · voz…
├── LICENSE                  MIT
└── THIRD_PARTY_NOTICES.md   atribuciones y licencias
```

## 📚 Documentación

| Documento | Contenido |
|---|---|
| [docs/PROGRESO.md](docs/PROGRESO.md) | **Empieza aquí:** hecho, en curso, pendiente y cómo seguir. |
| [docs/NUCLEO.md](docs/NUCLEO.md) | Prototipo de núcleo en Blood: qué hace, cómo se usa y qué le falta. |
| [docs/MEMORIA.md](docs/MEMORIA.md) | Memoria JSONL append-only: formato, permisos 600, comandos y límites. |
| [docs/CONOCIMIENTO.md](docs/CONOCIMIENTO.md) | Conocimiento enseñado («no sé → enséñame»): formato, permisos 600, comandos y límites. |
| [docs/PERFIL.md](docs/PERFIL.md) | Perfil local y alias de aplicaciones: `profile.json`, flujo en el chat y límites. |
| [docs/ORDENES.md](docs/ORDENES.md) | Órdenes enseñadas: `orders.jsonl`, enseñanza explícita y límites. |
| [docs/APPS.md](docs/APPS.md) | Lanzador de aplicaciones con lista cerrada (`apps.json`), confirmación y límites. |
| [docs/AUDITORIA.md](docs/AUDITORIA.md) | Registro auditable de acciones externas (`audit.jsonl`). |
| [docs/SERVICIO.md](docs/SERVICIO.md) | CI en GitHub y servicio systemd de usuario: instalación, logs y límites. |
| [docs/CHAT-UI.md](docs/CHAT-UI.md) | Maqueta de interfaz gráfica para el chat: cómo abrirla, qué simula y qué falta. |
| [docs/VERSIONADO.md](docs/VERSIONADO.md) | Cómo se versiona el proyecto (SemVer, alpha/beta/rc). |
| [docs/DISENO.md](docs/DISENO.md) | Arquitectura, núcleo probabilístico, fases y decisiones. |
| [docs/FILOSOFIA.md](docs/FILOSOFIA.md) | Principios: mono con editor, ELIZA, honestidad, «no sé». |
| [docs/MATEMATICAS.md](docs/MATEMATICAS.md) | Bayes, Thompson, coseno y entropía, con límites. |
| [docs/PROTOTIPO-VOZ.md](docs/PROTOTIPO-VOZ.md) | Comandos de voz, protocolo, mediciones y límites. |
| [docs/VOZ-DUENO.md](docs/VOZ-DUENO.md) | Filtro por voz del dueño: propuesta (filtro, no llave). |
| [docs/OSS.md](docs/OSS.md) | Proyectos open source evaluados y qué adaptar. |
| [docs/PARA-IA.md](docs/PARA-IA.md) | Guía breve para que otra IA continúe el proyecto. |

## 🗺️ Hoja de ruta

- [x] **Fase 0** — equipo, herramientas, núcleo de intenciones y NLG en Blood.
- [x] **Prototipo de voz** — wake en dos etapas, Whisper, Piper y prueba en vivo.
- [ ] **Calibrar el wake** — negativas reales y «Hola/Hey Neri» con voz real.
- [ ] **Capturar la orden** tras el wake y actuar con una lista cerrada de acciones.
- [x] **Prototipo de núcleo** — features, Naive Bayes, router, ELIZA y memoria en RAM (ver [docs/NUCLEO.md](docs/NUCLEO.md)).
- [x] **Memoria JSONL append-only** — `memoria.jsonl` + esquema, permisos `600`, correcciones y borrado con historial ([docs/MEMORIA.md](docs/MEMORIA.md)).
- [x] **Chat y maqueta de interfaz** — sesión de chat en Blood y prototipo visual local ([docs/CHAT-UI.md](docs/CHAT-UI.md)).
- [x] **Memoria conectada al núcleo** — carga de recuerdos y guardado de episodios en `memoria.jsonl` salvo crisis.
- [x] **«No sé → enséñame»** — `knowledge.jsonl` con permisos `600`, flujo en el chat y recuperación entre procesos (ver [docs/CONOCIMIENTO.md](docs/CONOCIMIENTO.md)).
- [x] **Perfil y alias de apps** — `profile.json` con permisos `600`, flujo «¿Qué aplicación es?» y resolución de alias (ver [docs/PERFIL.md](docs/PERFIL.md)).
- [x] **Corrección y olvido** — corrección/borrado append-only de conocimiento y borrado total confirmado de memoria, conocimiento y perfil.
- [x] **Compactación explícita** — `memoria compactar <N>` y `conocimiento compactar` con `--confirmar`, atómicos y con permisos `600`.
- [x] **Lanzador de apps con lista cerrada** — `apps.json` con binarios permitidos, sin shell y con confirmación explícita `sí/no` (ver [docs/APPS.md](docs/APPS.md)).
- [x] **Poda por antigüedad y baja importancia** — `nerivia memoria podar` con política determinista, ensayo sin `--confirmar` y confirmación explícita; conserva hechos, correcciones y borrados.
- [x] **Servicio systemd de usuario** — unidad instalable con `scripts/install-service.sh` y `--uninstall` (ver [docs/SERVICIO.md](docs/SERVICIO.md)).
- [ ] **CI en GitHub Actions** — workflow listo en `docs/ci-workflow.yml`; falta copiarlo a `.github/workflows/ci.yml` con un token que tenga scope `workflow`.
- [ ] **Release v0.1** — configuración TOML, logs estables y publicación.

Detalle y criterio de terminado por tarea en
[docs/PROGRESO.md](docs/PROGRESO.md).

## 🤝 Contribuir

<p align="center">
  <img src="assets/svg/contribucion.svg" alt="Cómo contribuir" width="100%">
</p>

1. Instala con `./scripts/setup-tools.sh` y comprueba
   `blood check && blood test` en verde.
2. Lee la [filosofía](docs/FILOSOFIA.md) y las reglas de continuación en
   [docs/PROGRESO.md](docs/PROGRESO.md).
3. Elige una tarea «En curso» o «Pensado», crea una rama y abre un cambio
   pequeño, con pruebas y documentación.

Lo esencial, siempre: **local, sin LLM/GPU en el camino crítico, honesta,
privada y sin shell dictado por voz**.

## 🏷️ Versionado

Nerivia usa **SemVer** (`MAJOR.MINOR.PATCH`). Mientras esté en `0.x.y` la
API y el comportamiento pueden cambiar.

```text
v0.1.0          prototipo reproducible (Linux, wake + comandos básicos)
v0.2.0-alpha.N  memoria/aprendizaje integrándose al núcleo
v0.3.0-beta.N   funciones principales completas, foco en estabilidad
v0.3.0-rc.N     candidato a release
v1.0.0          contrato externo estable
```

> Aún no hay release publicada. Detalle y criterio por etapa en
> [docs/VERSIONADO.md](docs/VERSIONADO.md).

## 📄 Licencia

**MIT** — ver [LICENSE](LICENSE). Ideas y patrones adaptados en
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); el logo de Blood
pertenece al proyecto [Blood](https://github.com/anomalyco/blood) (MIT).

<p align="center">
  <img src="assets/svg/footer.svg" alt="Nerivia" width="100%">
</p>
