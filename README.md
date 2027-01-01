# Nerivia

Asistente de voz local para Linux, escrita en [Blood](https://github.com/anomalyco/blood).
No es un modelo de lenguaje: es un núcleo determinista de órdenes y respuestas
que se vuelve más útil con un **núcleo probabilístico** de algoritmos clásicos
(sin GPU, sin LLM y sin nube) para entender, recordar y aprender del usuario.

Diseño completo, diagramas, hoja de ruta y decisiones: [docs/DISENO.md](docs/DISENO.md).

Otros documentos: [Filosofía](docs/FILOSOFIA.md), [Matemáticas](docs/MATEMATICAS.md),
[Guía para IA](docs/PARA-IA.md), [Voz del dueño](docs/VOZ-DUENO.md),
[Prototipo de voz](docs/PROTOTIPO-VOZ.md),
[Análisis del PC](docs/ANALISIS-PC.md) y [OSS](docs/OSS.md).

Estado: **fase 0 completada** (análisis del equipo, herramientas instaladas,
núcleo de intenciones + generador de respuestas en Blood, renombrado a Nerivia,
documentos nuevos y prototipo Python de charla/crisis) y **prototipo de voz
básico** en la rama `prototipo/voz`: escucha por micrófono, detecta «oye/hola/hey
Neri» y responde con voz local. Probado en vivo con voz real (micrófono de
audífonos con cable) el 31-12-2026 y con el nombre Nerivia el 1-1-2027; falta
el daemon y las pruebas de negativas.
El proyecto será open source en GitHub más adelante; por ahora es local (git ya
inicializado).

## Qué funciona ya

El núcleo en Blood no necesita micrófono ni red:

```sh
# Desde la raíz del repo, con blood en el PATH
blood run -- parse "Oye Neri, abre la calculadora"
# intent: abrir_app
# slot app: calculadora

blood run -- parse "Abre OpenCode y escribe una función en Blood que sume dos números"
# intent: abrir_opencode
# slot prompt: una función en Blood que sume dos números

blood run -- say abrir_ok Firefox
# Hecho, abro Firefox.

blood run -- wake "Oye Neri"
# wake: oye neri
# respuesta: ¿Sí? Dime.

blood run -- wake "Oye nada"
# sin wake

blood test   # 19 tests: plantillas, NLG, wake, voz y CLI
```

El CLI `nerivia parse` usa una configuración de ejemplo (apps y plantillas); la
carga desde `~/.config/nerivia/config.toml` y las acciones llegan en las
siguientes fases.

## Prototipo de voz

En la rama `prototipo/voz`, Nerivia ya responde a su nombre por voz; se probó en
vivo con voz real usando el **micrófono de unos audífonos con cable** (el
micrófono interno del Acer Aspire A315-42 no capta sonido). Detalles, límites y
cómo elegir la entrada en [docs/PROTOTIPO-VOZ.md](docs/PROTOTIPO-VOZ.md):

```sh
blood run -- mic          # medir 3 s de micrófono (RMS y pico en dBFS)
blood run -- diagnose     # niveles, Vosk y Whisper en unos segundos
blood run -- run          # escuchar y responder a «Oye Neri», «Hola Neri» o «Hey Neri»
blood run -- run --debug  # igual, con calibración, nivel y Vosk por stderr
```

El helper `tools/nerivia_voice.py` captura con `pw-record`, descarta la saturación
inicial del micrófono, propone candidatos de wake con Vosk, verifica con
Whisper `tiny` y habla con Piper + `pw-play`; el núcleo Blood
(`src/wake.blood`, `src/voz.blood`) decide si el texto es el wake y qué
responder. Todavía no ejecuta órdenes ni guarda audio. El **soporte de modelo**
queda para otra versión: el formato aún no está decidido y no se implementa
aquí.

## Prototipo Python y experimentos

`prototipo/nerivia_mono.py` es un boceto en Python (no es el núcleo Blood) de
charla reflexiva estilo ELIZA, muestreo de Thompson y red de seguridad de
crisis. Sus pruebas se ejecutan con:

```sh
python3 prototipo/test_nerivia.py
```

El **modo gestual** (dos aplausos para bajar la música y, si hace falta, un
gesto de palma abierta o «T» confirmado con cámara) está documentado en
[DISENO.md §6.5](docs/DISENO.md) como **experimento opcional, apagado por
defecto y sin guardar imágenes**. El prototipo vive en una rama aparte y
todavía no está integrado.

Para calibrar el wake con **voz real** hay un grabador local
(`tools/record_voice.py`) que pide 20 llamadas y 20 frases parecidas, primero
en silencio y luego con música, y guarda los WAV en
`~/.local/share/nerivia/voice-recordings/` (fuera del repo):

```sh
python3 tools/record_voice.py --list
python3 tools/record_voice.py --conditions silencio
python3 tools/record_voice.py --conditions musica --music-file ~/Música/tema.wav
```

Sin `--music-file`, la música se pone a mano cuando el script lo pida. Los
audios son locales y se borran con `rm -rf ~/.local/share/nerivia/voice-recordings`.

## Cómo aprende (y qué hace cuando no sabe)

Nerivia nunca inventa: si no conoce una app, una orden o un dato, lo dice y pide
que se lo enseñen. Lo enseñado se guarda en local y se usa la próxima vez.

```text
Usuario: Nerivia, ¿cuál es la capital de Francia?
Nerivia:    No lo sé. ¿Me lo enseñas?
Usuario: París.
Nerivia:    Vale, lo recordaré: la capital de Francia es París.
... más tarde ...
Usuario: Nerivia, ¿cuál es la capital de Francia?
Nerivia:    Según me enseñaste, París.
```

Lo mismo con alias de apps («abre el visual» → «No conozco "el visual". ¿Qué
aplicación es?» → «Visual Studio Code») y con órdenes nuevas, siempre que
mapeen a una acción segura de la lista cerrada. Las ideas de IA clásica que lo
hacen posible: vector hash de features, Naive Bayes + softmax, router de
especialistas, memoria recuperada por coseno y recencia, charla reflexiva
estilo ELIZA, respuestas con pesos aprendidos (bandido) y conocimiento
enseñado. Todo explicado con diagramas en [docs/DISENO.md](docs/DISENO.md).

## Arquitectura prevista

```text
micrófono (PipeWire)
   -> pw-record                     captura PCM 16 kHz mono
   -> Vosk (gramática de 2 palabras) candidato de palabra clave
   -> Whisper tiny                  verificación del wake (evita «oye, abre…»)
   -> faster-whisper base           orden dictada
   -> Blood                         intents + núcleo probabilístico + NLG
   -> acción                        abrir app / opencode run / continuar sesión
   -> Piper + pw-play               voz de respuesta
```

Decisiones tomadas tras medir este equipo (ver [docs/ANALISIS-PC.md](docs/ANALISIS-PC.md)):

- **Nombre**: **Nerivia** («oye Neri», «hola Neri», «hey Neri»). «Eris» se
  descartó porque suena como «eres» y ya hay proyectos con ese nombre.
- **Palabra clave**: Vosk con gramática restringida detecta candidatos en
  ~40 ms, pero la gramática forzada también confunde «Oye, abre el navegador»
  con «oye Neri». Por eso el wake se verifica en dos etapas antes de despertar;
  a futuro, modelo propio de openWakeWord.
- **Dictado**: `faster-whisper` modelo `base` en CPU con `initial_prompt` y
  `hotwords` (Firefox, OpenCode, Blood, Nerivia). `tiny` (~1,2 s) sirve para
  órdenes cortas y para verificar el wake; `small` (~8,5 s) no compensa.
- **Voz de respuesta**: Piper, voces `es_ES-davefx-medium` y
  `es_ES-sharvard-medium`; se usa como programa externo (GPL-3.0).
- **OpenCode**: `opencode run --format json --session <id> "<prompt>"` en el
  directorio del proyecto, sin `--auto` por defecto. La sesión se reutiliza
  para «continúa».
- **Sin LLM local en el camino crítico**: órdenes con plantillas y respuestas
  con gramática ponderada; lo probabilístico desambigua, recuerda y adapta.
- **GitHub**: publicación open source más adelante (decisión del usuario).

## Estructura

```text
main.blood              CLI de demostración (parse / say)
src/intents.blood       plantillas de frase, inspiradas en HassIL
src/nlg.blood           gramática de respuestas, inspirada en Tracery
prototipo/nerivia_mono.py  boceto Python: ELIZA, crisis y Thompson (no es el núcleo)
prototipo/test_nerivia.py  pruebas del prototipo Python
src/wake.blood          detección de «oye/hola/hey neri» sobre texto (camino crítico)
src/voz.blood           gramática de respuestas habladas básicas
tools/nerivia_voice.py     helper de voz: pw-record, Vosk, Whisper, Piper, eventos JSONL
tools/test_nerivia_voice.py pruebas sin micrófono del helper de voz
tools/record_voice.py   grabador local de voz real (silencio y música)
tools/requirements.txt  dependencias Python fijadas (vosk, faster-whisper, piper-tts)
scripts/setup-tools.sh  instalación sin sudo de Blood, uv, Python y modelos
docs/DISENO.md          diseño completo: arquitectura, núcleo probabilístico, fases
docs/FILOSOFIA.md       principios: mono con editor, ELIZA, privacidad, «no sé»
docs/MATEMATICAS.md     algoritmos y límites (Bayes, Thompson, coseno, entropía)
docs/PARA-IA.md         guía breve para continuar el proyecto
docs/VOZ-DUENO.md       propuesta de filtro por voz del dueño
docs/PROTOTIPO-VOZ.md   comandos, protocolo y mediciones del prototipo de voz
docs/ANALISIS-PC.md     análisis del equipo y resultados medidos
docs/OSS.md             proyectos open source evaluados y qué adaptar
THIRD_PARTY_NOTICES.md  atribuciones y licencias
```

Las herramientas y los modelos no viven dentro del repo: se instalan en
`~/.local/share/nerivia/` (`venv/` y `models/`). Blood va en `~/.blood` y `uv` en
`~/.local/bin`.

## Instalar las herramientas

```sh
./scripts/setup-tools.sh
```

El script no usa `sudo`: instala Blood, `uv`, Python 3.12 en un entorno
aislado, las dependencias de `tools/requirements.txt` y los modelos. Necesita
`curl`, `unzip` y `clang` (para compilar Blood).

Para el micrófono se usa `pw-record` de PipeWire (ya presente en PikaOS 4).
La reproducción usa `pw-play`. No hace falta `ffmpeg`: Piper escribe WAV y
`pw-play` lo reproduce.

## Próximas fases

0. **Experimentos en ramas aparte**: probar el prototipo de voz con voz humana
   real (llamadas al nombre y frases parecidas) y grabar 20 + 20 audios en
   silencio y con música para calibrar el wake; el experimento de gestos
   (dos aplausos y palma vs «T» sin guardar imágenes) queda en su rama.
1. **Núcleo probabilístico** (`text`, `features`, `classifier`, `router`):
   features hasheadas, Naive Bayes online + plantillas, softmax y router de
   especialistas, con tests.
2. **Memoria, conocimiento y conversación** (`memory`, `knowledge`,
   `reflection`, `dialogue`, `learner`, `style`): alias, hechos y órdenes
   enseñadas, flujo «no sé → enseñar», charla reflexiva, pesos aprendidos,
   olvido.
3. **Voz y acciones** (`tools/`, `actions`): el prototipo de voz ya tiene
   helper JSONL, wake en dos etapas y respuesta TTS; faltan captura de órdenes,
   lanzador de apps sin shell y puente con `opencode run`.
4. **Producto**: configuración TOML, CLI de memoria, servicio systemd de
   usuario y afinado con voz real.
5. **Publicación open source** (más adelante): CI con `blood check`/`blood test`/
   `blood lint`, release v0.1 y entrada en `awesome-blood`.

## Licencia

MIT. Las ideas y sintaxis adaptadas de otros proyectos se citan en
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Piper es GPL-3.0 y se usa
como programa externo, no se enlaza ni se copia su código.
