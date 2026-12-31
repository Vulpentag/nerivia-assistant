# Nara

Asistente de voz local para Linux, escrita en [Blood](https://github.com/anomalyco/blood).
No es un modelo de lenguaje: es un núcleo determinista de órdenes y respuestas
que se vuelve más útil con un **núcleo probabilístico** de algoritmos clásicos
(sin GPU, sin LLM y sin nube) para entender, recordar y aprender del usuario.

Diseño completo, diagramas, hoja de ruta y decisiones: [docs/DISENO.md](docs/DISENO.md).

Estado: **fase 0 completada** (análisis del equipo, herramientas instaladas,
núcleo de intenciones + generador de respuestas en Blood y renombrado a Nara).
Todavía no escucha por el micrófono. El proyecto será open source en GitHub
más adelante; por ahora es local.

## Qué funciona ya

El núcleo en Blood no necesita micrófono ni red:

```sh
# Desde la raíz del repo, con blood en el PATH
blood run -- parse "Oye Nara, abre la calculadora"
# intent: abrir_app
# slot app: calculadora

blood run -- parse "Abre OpenCode y escribe una función en Blood que sume dos números"
# intent: abrir_opencode
# slot prompt: una función en Blood que sume dos números

blood run -- say abrir_ok Firefox
# Hecho, abro Firefox.

blood test   # 13 tests: normalización, plantillas, comodines, NLG y CLI
```

El CLI `nara parse` usa una configuración de ejemplo (apps y plantillas); la
carga desde `~/.config/nara/config.toml` y la voz llegan en las siguientes
fases.

## Cómo aprende (y qué hace cuando no sabe)

Nara nunca inventa: si no conoce una app, una orden o un dato, lo dice y pide
que se lo enseñen. Lo enseñado se guarda en local y se usa la próxima vez.

```text
Usuario: Nara, ¿cuál es la capital de Francia?
Nara:    No lo sé. ¿Me lo enseñas?
Usuario: París.
Nara:    Vale, lo recordaré: la capital de Francia es París.
... más tarde ...
Usuario: Nara, ¿cuál es la capital de Francia?
Nara:    Según me enseñaste, París.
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

- **Nombre**: **Nara** («oye Nara», «hola Nara», «hey Nara»). «Eris» se
  descartó porque suena como «eres» y ya hay proyectos con ese nombre.
- **Palabra clave**: Vosk con gramática restringida detecta candidatos en
  ~40 ms, pero la gramática forzada también confunde «Oye, abre el navegador»
  con «oye Nara». Por eso el wake se verifica en dos etapas antes de despertar;
  a futuro, modelo propio de openWakeWord.
- **Dictado**: `faster-whisper` modelo `base` en CPU con `initial_prompt` y
  `hotwords` (Firefox, OpenCode, Blood, Nara). `tiny` (~1,2 s) sirve para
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
tools/requirements.txt  dependencias Python fijadas (vosk, faster-whisper, piper-tts)
scripts/setup-tools.sh  instalación sin sudo de Blood, uv, Python y modelos
docs/DISENO.md          diseño completo: arquitectura, núcleo probabilístico, fases
docs/ANALISIS-PC.md     análisis del equipo y resultados medidos
docs/OSS.md             proyectos open source evaluados y qué adaptar
THIRD_PARTY_NOTICES.md  atribuciones y licencias
```

Las herramientas y los modelos no viven dentro del repo: se instalan en
`~/.local/share/nara/` (`venv/` y `models/`). Blood va en `~/.blood` y `uv` en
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

1. **Núcleo probabilístico** (`text`, `features`, `classifier`, `router`):
   features hasheadas, Naive Bayes online + plantillas, softmax y router de
   especialistas, con tests.
2. **Memoria, conocimiento y conversación** (`memory`, `knowledge`,
   `reflection`, `dialogue`, `learner`, `style`): alias, hechos y órdenes
   enseñadas, flujo «no sé → enseñar», charla reflexiva, pesos aprendidos,
   olvido.
3. **Voz y acciones** (`tools/`, `actions`): helper Python con protocolo JSONL,
   wake en dos etapas, lanzador de apps sin shell y puente con `opencode run`.
4. **Producto**: configuración TOML, CLI de memoria, servicio systemd de
   usuario y afinado con voz real.
5. **Publicación open source** (más adelante): CI con `blood check`/`blood test`/
   `blood lint`, release v0.1 y entrada en `awesome-blood`.

## Licencia

MIT. Las ideas y sintaxis adaptadas de otros proyectos se citan en
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Piper es GPL-3.0 y se usa
como programa externo, no se enlaza ni se copia su código.
