# Analisis del equipo (30 de diciembre de 2026)

## Hardware y sistema

| Componente | Valor |
|---|---|
| Distribucion | PikaOS 4 (base Debian, PPA `pika/cockatiel`) |
| Kernel | 7.4.0-pikaos x86_64 |
| CPU | AMD Athlon 300U (2 nucleos, 4 hilos, ~3,18 GHz, Zen+) |
| RAM | 6,7 GiB totales; ~3,4 GiB disponibles en la medicion |
| Disco | 118 GiB, 39 GiB libres (68 % usado) |
| GPU | AMD Radeon Vega Mobile (Picasso/Raven 2), integrada (no se usa para IA) |
| Sesion | Wayland (escritorio Zoolander) |
| Portatil | Bateria `BAT1` presente |
| Audio | PipeWire 1.6.12 + WirePlumber, activos |

Fuente del microfono por defecto:
`alsa_input.pci-0000_05_00.6.analog-stereo` (Ryzen HD Audio Controller, estereo
analogico), sin silenciar y al 100 %. El sink de salida esta en marcha. No hay
microfono USB ni tarjeta dedicada.

## Software encontrado

| Herramienta | Estado inicial | Ahora |
|---|---|---|
| Blood | no instalado | 0.0.27 en `~/.blood/bin/blood` |
| uv | no instalado | 0.14.0 en `~/.local/bin/uv` |
| Python del sistema | 3.14.8 sin `pip` ni `ensurepip` | se usa Python 3.12.16 gestionado por uv |
| Clang | 23.1.0 | sirve para compilar Blood |
| `cmake`, `ninja`, `ffmpeg`, `notify-send`, `gh` | ausentes | no hacen falta para esta fase |
| `parecord`, `pw-record`, `pw-play`, `pactl` | presentes | se usara `pw-record`/`pw-play` |
| `opencode` | v2.7.0 en `~/.opencode/bin` | soporta `opencode run`, `--session`, `--format json` |
| `sudo` sin contrasena | no disponible | toda la instalacion se hizo en el home |

`~/.bashrc` ahora exporta `~/.local/bin` y `~/.blood/bin` al PATH.

## Herramientas instaladas para Nerivia

Directorio de datos: `~/.local/share/nerivia/` (fuera del repo, ignorado por git).

| Pieza | Version / modelo | Tamano |
|---|---|---|
| Python aislado | 3.12.16 via uv | ~450 MB el venv con dependencias |
| `vosk` | 0.3.45 | modelo `vosk-model-small-es-0.42` (~58 MB) |
| `faster-whisper` | 1.2.1 + ctranslate2 4.9.5 | modelos `tiny`, `base`, `small` (~680 MB en cache HF) |
| `piper-tts` | 1.9.3 + onnxruntime 1.32.0 | voces `es_ES-davefx-medium` y `es_ES-sharvard-medium` (~134 MB) |

Dependencias Python fijadas en `tools/requirements.txt`.

## Pruebas realizadas y resultados

Todas las pruebas de voz se hicieron con audio sintetico de Piper (no habia una
persona hablando al microfono), asi que la precision con voz real y ruido de
habitacion habra que medirla en la siguiente fase.

### Captura

- `pw-record --rate 16000 --channels 1 --format s16 fichero.wav` funciono:
  61 430 bytes en 2 s (16 kHz, mono, 16 bits).
- `parecord --raw` devolvio 0 bytes en la prueba; `parecord --file-format=wav`
  solo escribio la cabecera. **Usar `pw-record`**.

### Palabra clave con Vosk

Pruebas iniciales (con el nombre de trabajo anterior, "Eris", y audio
sintetizado por Piper): frases "Oye Eris", "Eris", "Hola Eris", "Hey Eris",
y distractores como "Eres muy listo", "Oye, abre el navegador" y
"Abre OpenCode".

- Con gramatica `["oye eris", "hola eris", "hey eris"]`, Vosk tardo ~40-150 ms
  y reconocio correctamente las tres frases de dos palabras.
- Problema: la gramatica tambien acepta trozos sueltos. "Eres muy listo" y
  "Abre OpenCode..." se reconocieron como `eris` suelto (confianza 1,0). Un
  simple "eres" en una frase cualquiera dispararia la asistente.
- Mitigacion inicial: exigir que el texto final fuese exactamente una frase de
  dos palabras de la lista (`oye eris`, `hola eris`, `hey eris`). "Eris" a
  secas no despertaba.

Pruebas con el nombre definitivo "Nerivia" (30-12-2026, audio sintetico de Piper,
voces davefx y sharvard, gramatica `["oye neri", "hola neri", "hey neri"]`):

- "Oye Neri", "Hola Neri" y "Hey Neri" se reconocieron exactas en 34-45 ms.
- **Problema nuevo:** "Oye, abre el navegador" y "Oye, nada" tambien se
  devolvieron como `oye neri` (confianza 0,97-1,0). La gramatica forzada
  convierte cualquier "oye ..." parecido en la frase de wake. Exigir solo la
  frase exacta de dos palabras **no basta**.
- "Nerivia" suelto no pasa el filtro de frase exacta; "Eres muy listo" devolvio
  `hey` o `nerivia` con confianza baja (0,5-0,55), no una frase de wake completa.
- **Verificacion en dos etapas (probada con Whisper tiny):** reconocio bien
  "Oye Neri" y descarto "Oye, abre el navegador" (transcrito como "Oye, abre
  el navegador"), pero confundio "Oye, nada" con "Oye Neri" y fallo con la
  frase completa "Oye, Neri, abre Firefox" ("Buenas tardes"). Es una mejora,
  no una solucion cerrada; hay que calibrar con voz real y probar `base`.
- Conclusion: usar Vosk solo como spotter de candidatos y verificar antes de
  despertar; a futuro, entrenar un modelo propio de openWakeWord para "Nerivia".
  En este equipo de 2 nucleos, entrenar ese modelo no es practico ahora.

### Dictado con faster-whisper

Audio: "Abre Firefox" (1,25 s) y "Abre OpenCode y escribe una funcion en Blood
que sume dos numeros" (3,68 s). Tiempos medidos en CPU con 4 hilos, `int8`,
`beam_size=1`, `language="es"`, materializando el resultado completo.

| Modelo | "Abre Firefox" | Frase larga | Calidad observada |
|---|---|---|---|
| `tiny` | ~1,2 s | ~1,3 s | "Firefox" y "Blood" solo con prompt+hotwords; "sumeros" |
| `base` | ~2,3 s | ~2,6 s | "Abre Firefox" y "Blood" correctos con prompt+hotwords; "sume" |
| `small` | ~8,3 s | ~8,7 s | similar a base en estas pruebas, 3-4 veces mas lento |

Conclusion: **`base` como modelo por defecto** y `tiny` como opcion rapida.
`small` queda descartado para este hardware.

Ajustes que mejoraron el reconocimiento:

- `initial_prompt`: "El usuario habla con Nerivia, una asistente para Linux.
  Aplicaciones: Firefox, OpenCode. Ordenes: abre Firefox, abre OpenCode y
  escribe codigo en Blood."
- `hotwords`: "Nerivia, Firefox, OpenCode, Blood".
- Pasar directamente un array numpy float32 a 16 kHz. La ruta de fichero de
  faster-whisper 1.2.1 falla con `av` 19.1.0
  (`open() got an unexpected keyword argument 'metadata_errors'`).

### Sintesis con Piper

- Una frase corta tarda ~1,0 s y una larga ~1,5 s, incluyendo el arranque del
  proceso y la carga del modelo.
- Las dos voces descargan y sintetizan sin errores. Se puede cambiar de voz
  con `-m`; no hace falta `ffmpeg`.

## Limitaciones y decisiones para el diseno

- 2 nucleos y 6,7 GiB de RAM: el LLM local no es viable aqui; el camino
  critico debe ser determinista y ligero.
- La sesion es Wayland; no hay `wtype` ni `ydotool` instalados, asi que no se
  inyectara texto en ventanas: OpenCode se invoca con `opencode run`.
- Sin `sudo` sin contrasena: las herramientas van en el home y los modelos en
  `~/.local/share/nerivia`.
- El microfono interno puede tener ruido; conviene VAD/endpointing antes de
  transcribir. `blood-vad` (Silero VAD en Blood) es el candidato para eso.
