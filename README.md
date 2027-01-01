<p align="center">
  <img src="assets/banner.svg" alt="Nerivia — asistente de voz local para Linux, escrita en Blood" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licencia MIT" src="https://img.shields.io/badge/Licencia-MIT-22c55e?style=for-the-badge"></a>
  <img alt="Linux" src="https://img.shields.io/badge/Sistema-Linux-0ea5e9?style=for-the-badge&logo=linux&logoColor=white">
  <img alt="Blood" src="https://img.shields.io/badge/Hecha%20en-Blood-8b5cf6?style=for-the-badge">
  <img alt="Sin LLM ni GPU" src="https://img.shields.io/badge/Camino%20cr%C3%ADtico-Sin%20LLM%20%C2%B7%20Sin%20GPU-f97316?style=for-the-badge">
</p>

<p align="center"><em>Un camino que se hace contigo.</em></p>

**Nerivia** es una asistente de voz local para Linux escrita en [Blood](https://github.com/anomalyco/blood).
No es un modelo de lenguaje ni una persona: es un núcleo determinista de órdenes y
respuestas que se vuelve más útil con **algoritmos clásicos** (Naive Bayes, muestreo de
Thompson, similitud por coseno, ELIZA) para entender, recordar y aprender de ti.

Todo ocurre en tu equipo: **sin nube, sin LLM y sin GPU en el camino crítico**. Lo que
aprende se queda en local, se puede revisar, corregir y borrar.

---

## ✨ Qué hace hoy

| Área | Estado |
|---|---|
| 🎙️ **Wake por voz** | Responde a **«Oye Neri»**, **«Hola Neri»** y **«Hey Neri»** con voz local. Probado en vivo con voz humana real. |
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

## 🧭 Cómo funciona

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
├── main.blood                  CLI de Blood: parse, say, wake, mic, run, diagnose
├── package.blood               paquete nerivia
├── src/
│   ├── intents.blood           plantillas de frase (inspiradas en HassIL)
│   ├── nlg.blood               gramática de respuestas (inspirada en Tracery)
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
│   └── banner.svg              portada del proyecto
├── docs/                       diseño, filosofía, matemáticas y mediciones
├── LICENSE                     MIT
└── THIRD_PARTY_NOTICES.md      atribuciones y licencias
```

## 📚 Documentación

| Documento | Contenido |
|---|---|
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
externo, sin enlazar ni copiar su código.
