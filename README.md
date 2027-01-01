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
  <img alt="Progreso" src="https://img.shields.io/badge/Progreso-~40%25-a78bfa?style=for-the-badge">
</p>

<p align="center"><em>Un camino que se hace contigo.</em></p>

**Nerivia** es una asistente de voz local para Linux escrita en [Blood](https://github.com/anomalyco/blood).
No es un modelo de lenguaje ni una persona: es un núcleo determinista de órdenes y
respuestas que se vuelve más útil con **algoritmos clásicos** (Naive Bayes, muestreo de
Thompson, similitud por coseno, ELIZA) para entender, recordar y aprender de ti.

Todo ocurre en tu equipo: **sin nube, sin LLM y sin GPU en el camino crítico**. Lo que
aprende se queda en local, se puede revisar, corregir y borrar.

<p align="center">
  <img src="assets/svg/nombre.svg" alt="El nombre Nerivia" width="100%">
</p>

<p align="center">
  <img src="assets/svg/separador.svg" alt="" width="100%">
</p>

---

## 📊 Progreso del proyecto

<p align="center">
  <img src="assets/svg/estado-pruebas.svg" alt="Estado real de las pruebas" width="100%">
</p>

<p align="center">
  <img src="assets/svg/progress.svg" alt="Progreso del proyecto Nerivia: fase 0 completada, prototipo de voz en curso, aprendizaje y memoria en diseño" width="100%">
</p>

<p align="center">
  <img src="assets/svg/contribucion.svg" alt="Cómo contribuir" width="100%">
</p>

| ✅ Hecho | 🟡 En curso | ⬜ Pensado |
|---|---|---|
| **Fase 0: núcleo Blood, instalador, documentación y repo público.** | **Prototipo de voz: wake y TTS probados en vivo; faltan negativas reales y capturar la orden.** | **Núcleo probabilístico, memoria, conocimiento, acciones seguras, config y servicio.** |

> [!TIP]
> ¿Quieres saber **qué falta, en qué orden y cómo continuar**? Toda la guía de avance
> para una persona tercera está en **[docs/PROGRESO.md](docs/PROGRESO.md)**: hechos,
> tareas siguientes con criterios de terminado, archivos clave y reglas del proyecto.

## ✨ Qué hace hoy

| Área | Estado |
|---|---|
| 🎙️ **Wake por voz** | Respondido en vivo con voz real a **«Oye Neri»** (3/3 llamadas). Las variantes **«Hola Neri»** y **«Hey Neri»** están en pruebas con voz real; el wake por texto funciona para las tres. |
| 🧩 **Núcleo en Blood** | Plantillas de intención (`intents.blood`), gramática de respuestas (`nlg.blood`), wake (`wake.blood`) y voz (`voz.blood`). 19 tests. |
| 🛡️ **Privacidad** | No guarda audio del micrófono, no envía datos a la red y no ejecuta shell dictado por voz. |
| 🧠 **Aprendizaje (diseño)** | Memoria local, conocimiento enseñado, «no sé / enséñame» y charla reflexiva. Boceto en Python y diseño completo en [docs/DISENO.md](docs/DISENO.md). |
| 🎛️ **Experimentos** | Modo música/gestos (dos aplausos + gesto) documentado y aislado, apagado por defecto y sin guardar imágenes. |

> [!NOTE]
> El **soporte de modelo** (enchufar un modelo de probabilidades o lenguaje externo) queda
> para otra versión: su formato aún no está decidido y no se implementa aquí.

## 🚀 Inicio rápido

Requisitos: Linux con PipeWire (`pw-record` / `pw-play`) y las herramientas de compilación
habituales (`curl`, `unzip`, `clang`). El instalador **no usa `sudo`**.

```sh
git clone https://github.com/Vulpentag/nerivia-assistant.git
cd nerivia

# Instala Blood, uv, Python 3.12, dependencias y modelos en ~/.local/share/nerivia
./scripts/setup-tools.sh

export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"
blood check
blood test
```

El núcleo no necesita micrófono ni red:

```sh
blood run -- parse "Oye Neri, abre la calculadora"
# intent: abrir_app
# slot app: calculadora

blood run -- parse "Abre OpenCode y escribe una función en Blood que sume dos números"
# intent: abrir_opencode
# slot prompt: una función en Blood que sume dos números

blood run -- say abrir_ok Firefox        # -> Hecho, abro Firefox.
blood run -- wake "Oye Neri"             # -> wake: oye neri / respuesta: ¿Sí? Dime.
blood run -- wake "Oye nada"             # -> sin wake
```

Las herramientas y los modelos se instalan fuera del repo, en `~/.local/share/nerivia/`
(`venv/` y `models/`). Blood va en `~/.blood` y `uv` en `~/.local/bin`.

## 🩸 Hecha en Blood

<p align="center">
  <a href="https://blood-lang.org">
    <img src="assets/blood.svg" alt="Blood" width="230">
  </a>
  <br>
  <sub><em>Un lenguaje compilado, rápido y open source.</em></sub>
</p>

El **núcleo que decide** —intenciones, respuestas, wake y voz— está escrito en
[Blood](https://github.com/anomalyco/blood). Los helpers de audio (captura, Vosk,
Whisper, Piper) son procesos externos pequeños que solo convierten voz en eventos y
texto en voz; la decisión siempre vuelve a Blood.

## 🎨 Logo y marca

Nerivia tiene identidad visual propia:

- **`assets/svg/banner.svg`**: portada del proyecto (fondo crema `#F7F3E8`, tinta `#1F1D1B`, acento `#B5533C`; sin degradados, brillos, 3D, robots, cerebros ni ondas de voz genéricas). *(aprobada, sin alterar)*
- **`assets/blood.svg`**: logo oficial de Blood, proyecto MIT.
- **`assets/svg/progress.svg`**: barra de progreso orientativa, con la misma paleta crema.
- **Estructura de assets SVG** (en `assets/svg/`):
  - `banner.svg` – portada del proyecto
  - `sellos.svg` – sellos de estado y licencia
  - `separador.svg` – separador visual
  - `nombre.svg` – origen del nombre "Nerivia"
  - `filosofia.svg` – principios del proyecto
  - `arquitectura.svg` – arquitectura del sistema
  - `equipo.svg` – hardware del equipo de desarrollo
  - `mono-editor.svg` – aprendizaje con muestra de Thompson
  - `aprendizaje.svg` – muestreo de Thompson y beta
  - `voz-aprendizaje.svg` – voz y aprendizaje
  - `memoria-baul.svg` – memoria local y baúl de conocimiento
  - `seguridad.svg` – límites y cuidados
  - `estado-pruebas.svg` – estado real de las pruebas
  - `contribucion.svg` – cómo contribuir
  - `footer.svg` – pie de página
- **Futuro**: avatar 2D/3D opcional en glTF/VRM, configurables por el usuario y optimizados para CPU integrada.

## 🎤 Configuración de voz y personalidad

Nerivia permite configurar la voz y el "estilo" de respuesta sin cambiar el núcleo:

| Parámetro | Valores | Descripción |
|---|---|---|
| `voice` | `es_ES-sharvard-medium.onnx`, `es_ES-davefx-medium.onnx` | Modelo de síntesis de voz Piper |
| `personality` | `serena`, `breve`, `cercana`, `juguetona` | **Cambia el tono** de las respuestas habladas, nunca la honestidad ni la seguridad. |
| `speed` | `0.5` – `2.0` | Velocidad de habla (1.0 = normal) |
| `verify_model` | `tiny`, `base`, `small` | Modelo Whisper para verificar wake phrases |

**Ejemplo de configuración** (`~/.config/nerivia/config.json`):

```json
{
  "voice": "es_ES-davefx-medium.onnx",
  "personality": "juguetona",
  "speed": 1.1,
  "verify_model": "base"
}
```

Usa `nerivia config set voice=es_ES-sharvard-medium.onnx personality=serena speed=1.0 verify-model=tiny` para cambiar desde el CLI.

**Nota:** Los cambios de `personality` solo modifican el patrón de la gramática de respuestas (ver [src/voz.blood](src/voz.blood)), nunca la estructura ni la honestidad del sistema.

## 🎙️ Hablar con Nerivia

```sh
blood run -- mic          # mide 3 s de micrófono (RMS y pico en dBFS)
blood run -- diagnose     # niveles, Vosk y Whisper en unos segundos
blood run -- run          # escucha y responde a «Oye Neri», «Hola Neri» o «Hey Neri»
blood run -- run --debug  # igual, con calibración, nivel y Vosk por stderr
```

El helper [`tools/nerivia_voice.py`](tools/nerivia_voice.py) captura con `pw-record`,
descarta la saturación inicial del micrófono, propone candidatos de wake con **Vosk**,
verifica con **Whisper `tiny`** y habla con **Piper + `pw-play`**. El núcleo Blood decide si
el texto es el wake y qué responder. Después de hablar limpia el búfer y suprime la
entrada para no despertarse con su propia voz.

> [!TIP]
> En el portátil de desarrollo (Acer Aspire A315-42) el micrófono interno no capta sonido;
> se usa el micrófono de unos audífonos con cable. Cómo seleccionarlo, mediciones y
> límites en [docs/PROTOTIPO-VOZ.md](docs/PROTOTIPO-VOZ.md).

## 🌱 Filosofía

<p align="center">
  <img src="assets/svg/filosofia.svg" alt="Filosofía del proyecto Nerivia" width="100%">
</p>

> ### Un camino que se hace contigo.
>
> Nerivia no llega sabiéndolo todo: aprende de lo que le enseñas, de lo que valoras y de
> tus hábitos. No es una persona, ni un modelo de lenguaje, ni una terapeuta. No promete
> entenderlo todo.

| | Principio | En la práctica |
|---|---|---|
| 🏠 | **Es tuya.** | Lo que aprende queda en tu equipo; puedes verlo, corregirlo y borrarlo. |
| 🤍 | **Es honesta.** | Si no sabe, lo dice y pregunta. Si le preguntas, dice que es un programa. |
| 🧭 | **Propone, tú decides.** | Sugiere hábitos; las acciones delicadas piden confirmación. |
| 🛡️ | **Cuida.** | Ante señales de riesgo deja los juegos de frases y dirige hacia ayuda humana. |
| 🌱 | **Crece en pequeño.** | Funciona en un equipo modesto y es abierta. |

Sus ideas: el **mono con editor** (proponer, seleccionar, recordar), **ELIZA** (reflejar
sin fingir comprensión), **Turing**, la **habitación china** y **Blood** (un lenguaje
joven para un proyecto que también está aprendiendo).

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

<p align="center">
  <img src="assets/svg/seguridad.svg" alt="Seguridad, límites y cuidados" width="100%">
</p>

📖 Filosofía completa: **[docs/FILOSOFIA.md](docs/FILOSOFIA.md)**.

## 🧭 Cómo funciona

<p align="center">
  <img src="assets/svg/arquitectura.svg" alt="Arquitectura del sistema Nerivia" width="100%">
</p>

<p align="center">
  <img src="assets/svg/equipo.svg" alt="Equipo de desarrollo" width="100%">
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

- **Dos etapas de wake:** Vosk con gramática restringida propone el candidato; Whisper
  verifica la ventana reciente para evitar que «Oye, abre…» despierte a Nerivia.
- **Sin LLM en el camino crítico:** órdenes con plantillas y respuestas con gramática
  ponderada; lo probabilístico desambigua, recuerda y adapta.
- **Voz local:** Piper como programa externo (GPL-3.0), sin enlazar su código.

## 📁 Estructura del repositorio

```text
.
├── main.blood                  CLI de Blood: parse, say, wake, config, opencode, mic, run, diagnose
├── package.blood               paquete nerivia
├── src/
│   ├── config.blood            configuración local (voz, personalidad, velocidad, verificador)
│   ├── intents.blood           plantillas de frase (inspiradas en HassIL)
│   ├── model_opt.blood         presupuesto de modelos 3D (glTF/GLB)
│   ├── nlg.blood               gramática de respuestas (inspirada en Tracery)
│   ├── opencode.blood          puente seguro con OpenCode (sin --auto)
│   ├── wake.blood              detección de «oye/hola/hey neri» en texto
│   └── voz.blood               respuestas habladas y selección ponderada
├── tools/
│   ├── nerivia_voice.py        helper: pw-record, Vosk, Whisper, Piper, JSONL
│   ├── test_nerivia_voice.py   pruebas sin micrófono del helper
│   ├── record_voice.py         grabador local para calibrar el wake
│   └── requirements.txt        dependencias Python fijadas
├── prototipo/
│   ├── nerivia_mono.py         boceto Python: ELIZA, crisis y Thompson
│   └── test_nerivia.py         pruebas del boceto
├── scripts/
│   └── setup-tools.sh          instalación sin sudo de herramientas y modelos
├── assets/
│   ├── blood.svg               logo de Blood
│   └── svg/
│       ├── banner.svg          portada del proyecto (aprobada, sin alterar)
│       ├── sellos.svg          sellos de estado y licencia
│       ├── separador.svg       separador visual
│       ├── nombre.svg          origen del nombre "Nerivia"
│       ├── filosofia.svg       principios del proyecto
│       ├── arquitectura.svg    arquitectura del sistema
│       ├── mono-editor.svg     aprendizaje con muestra de Thompson
│       ├── aprendizaje.svg     muestreo de Thompson y beta
│       ├── seguridad.svg       límites y cuidados
│       ├── equipo.svg          hardware del equipo de desarrollo
│       ├── progress.svg        barra de progreso del proyecto
│       ├── footer.svg          pie de página
│       ├── voz-aprendizaje.svg voz y aprendizaje
│       ├── memoria-baul.svg    memoria local y baúl de conocimiento
│       ├── estado-pruebas.svg  estado real de las pruebas
│       └── contribucion.svg    cómo contribuir
├── docs/
│   ├── PROGRESO.md             guía de avance y continuación para terceros
│   ├── FILOSOFIA.md            principios del proyecto
│   └── ...                     diseño, matemáticas, voz y mediciones
├── LICENSE                     MIT
└── THIRD_PARTY_NOTICES.md      atribuciones y licencias
```

## 📚 Documentación

| Documento | Contenido |
|---|---|
| [docs/PROGRESO.md](docs/PROGRESO.md) | **Empieza aquí si quieres continuar:** hecho, en curso, pendiente y cómo seguir. |
| [docs/DISENO.md](docs/DISENO.md) | Diseño completo: arquitectura, núcleo probabilístico, fases y decisiones. |
| [docs/FILOSOFIA.md](docs/FILOSOFIA.md) | Principios: el mono con editor, ELIZA, honestidad, «no sé». |
| [docs/MATEMATICAS.md](docs/MATEMATICAS.md) | Algoritmos y límites: Bayes, Thompson, coseno, entropía. |
| [docs/PROTOTIPO-VOZ.md](docs/PROTOTIPO-VOZ.md) | Comandos, protocolo, mediciones y límites del prototipo de voz. |
| [docs/VOZ-DUENO.md](docs/VOZ-DUENO.md) | Propuesta de filtro por voz del dueño (como filtro, no como llave). |
| [docs/ANALISIS-PC.md](docs/ANALISIS-PC.md) | Análisis del equipo y resultados medidos. |
| [docs/OSS.md](docs/OSS.md) | Proyectos open source evaluados y qué adaptar. |
| [docs/PARA-IA.md](docs/PARA-IA.md) | Guía breve para que otra IA continúe el proyecto. |

## 🗺️ Hoja de ruta

- [x] **Fase 0** — análisis del equipo, herramientas, núcleo de intenciones y NLG en Blood.
- [x] **Prototipo de voz** — wake en dos etapas, verificación con Whisper, respuesta con Piper
      y prueba en vivo con micrófono de audífonos.
- [ ] **Calibrar el wake** — negativas reales («oye nada», ruido, música) y «hey neri» con voz real.
- [ ] **Captura de órdenes** — transcribir y actuar después del wake.
- [ ] **Núcleo probabilístico y memoria** — features hasheadas, Naive Bayes online, router de
      especialistas, alias y hechos enseñados, flujo «no sé → enséñame».
- [ ] **Acciones seguras** — lanzador de apps sin shell y puente con `opencode run` (sin `--auto`).
- [ ] **Producto** — configuración TOML, CLI de memoria, servicio systemd de usuario y CI.

Detalle de cada tarea y su criterio de terminado en **[docs/PROGRESO.md](docs/PROGRESO.md)**.

## 🤝 Cómo contribuir

¿Te interesa el proyecto? Empieza por [docs/PROGRESO.md](docs/PROGRESO.md):

1. Instala con `./scripts/setup-tools.sh` y comprueba que `blood check && blood lint && blood test` pasa.
2. Lee [docs/FILOSOFIA.md](docs/FILOSOFIA.md) y las reglas de [docs/PROGRESO.md](docs/PROGRESO.md#-cómo-continuar-para-una-persona-tercera).
3. Elige una tarea de la sección «En curso» o «Pensado», crea una rama y abre un cambio
   pequeño con pruebas y documentación.
4. Respeta lo esencial: **local, sin LLM/GPU en el camino crítico, honesta, privada y sin
   shell dictado por voz**.

## 🔐 Privacidad y límites

- **Local por diseño:** sin red, sin nube, sin LLM y sin GPU en el camino crítico.
- **Audio:** no se guardan grabaciones del micrófono; la ventana vive en memoria. El WAV de
  respuesta es temporal y se borra siempre.
- **Seguridad:** sin shell arbitraria por voz; las acciones delicadas pedirán confirmación.
- **Honestidad:** Nerivia no finge ser humana; si no sabe, lo dice y pregunta.
- **Crisis:** la red de seguridad del prototipo es una lista de expresiones y necesita
  revisión por alguien con formación en salud mental y confirmar los teléfonos del país.
- **Voz del dueño:** el filtro por voz está propuesto, no implementado todavía.

## 📄 Licencia y créditos

Distribuida bajo licencia **MIT** (ver [LICENSE](LICENSE)). Las ideas, sintaxis y patrones
adaptados de otros proyectos están citados en
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Piper es GPL-3.0 y se usa como programa
externo, sin enlazar ni copiar su código. El logo de Blood pertenece al proyecto
[Blood](https://github.com/anomalyco/blood) (MIT).

<p align="center">
  <img src="assets/svg/footer.svg" alt="Nerivia" width="100%">
</p>
