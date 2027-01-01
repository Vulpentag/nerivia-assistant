# Proyectos open source evaluados

Consulta hecha con la API de GitHub y PyPI el 30 de diciembre de 2026. Las
estrellas son las que habia en ese momento.

## Piezas adaptadas ya (en Blood)

| Proyecto | Licencia | Estrellas | Que se tomo | Donde |
|---|---|---|---|---|
| [Tracery](https://github.com/galaxykate/tracery) | Apache-2.0 | 2,2k | Gramatica de simbolos `#nombre#` con alternativas | `src/nlg.blood`: expansion recursiva, pesos por alternativa, variables y selector por situacion (`abrir_ok` -> `abrir` -> `generico`), semilla determinista |
| [HassIL](https://github.com/home-assistant/hassil) | Apache-2.0 | 124 | Lenguaje de plantillas de frase de Home Assistant | `src/intents.blood`: subconjunto en Blood con `(a|b)`, `[opcional]`, `{lista:slot}`, `<regla>` y comodin `{*:slot}` al final |

En ambos casos se reescribio el concepto en Blood; no se copio codigo de esos
repositorios. Los detalles de licencia estan en `THIRD_PARTY_NOTICES.md`.

## Herramientas adoptadas

| Proyecto | Licencia | Estrellas | Uso en Nerivia |
|---|---|---|---|
| [Vosk](https://github.com/alphacep/vosk-api) | Apache-2.0 | 15,3k | Palabra clave "oye Neri" con gramatica restringida (~40-150 ms) |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | 27,9k | Dictado de la orden con `base` en CPU |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | GPL-3.0-or-later | 6,8k | Voz de respuesta; se ejecuta como proceso externo (`piper -m ... -f ...`) |
| [OpenCode](https://github.com/anomalyco/opencode) (ya instalado, v2.7.0) | MIT | - | `opencode run` para mandar la tarea de codigo y reutilizar sesion |

Nota de licencias: Piper es GPL-3.0. Nerivia lo invoca como programa separado y no
enlaza ni copia su codigo, asi que el nucleo de Nerivia puede seguir siendo MIT.
El Piper antiguo (`rhasspy/piper`, MIT, 11,4k estrellas) esta archivado desde
2025; se usa el proyecto activo `OHF-Voice/piper1-gpl`.

## Proyectos para adaptar en las siguientes fases

| Proyecto | Licencia | Estrellas | Que tomar | Cuando |
|---|---|---|---|---|
| [Mumbles](https://github.com/Vyeche/Mumbles) | MIT | nuevo (2026) | Patron de captura con `pw-record`, umbral de silencio por RMS, filtro de alucinaciones de Whisper ("thank you", "subscribe", etc.), carga de faster-whisper con `cpu_threads=min(8, cpu_count)`. Ya existe un agente Blood en su repo | Fase 1 (helper de voz) |
| [blood-vad](https://github.com/y0u-0/blood-vad) | MIT | 2 | Silero VAD en Blood puro (20 KB de WASM + modelo de 1 MB, sin ONNX Runtime) con `VadIterator` para detectar fin de habla; libreria nativa con ABI C | Fase 1/2 (endpointing) |
| [openWakeWord](https://github.com/dscripka/openWakeWord) | Apache-2.0 | 3,0k | Modelo de palabra clave entrenable para "Nerivia"; mejor que Vosk para evitar falsos positivos | Fase 4, cuando haya datos/tiempo |
| [Wyoming](https://github.com/OHF-Voice/wyoming) | MIT | 432 | Protocolo JSONL + PCM para separar microfono, STT y TTS en servicios; inspiracion para el IPC JSONL entre Blood y los helpers | Fase 1/3, opcional |
| [Leon](https://github.com/leon-ai/leon) | MIT | 17,8k | Organizacion de skills/intenciones y respuestas por contexto | Referencia de diseno |
| [OpenVoiceOS](https://github.com/OpenVoiceOS/ovos-core) | Apache-2.0 | 303 | Ideas de pipeline de asistente; demasiado pesado para este equipo | Solo referencia |
| [Home Assistant Wyoming servers](https://github.com/rhasspy/wyoming-faster-whisper) | MIT/Apache-2.0 | - | Alternativa a integrar las librerias directamente: usar servidores Wyoming ya hechos (faster-whisper, piper, vosk) por TCP | Si se quiere desacoplar mas |

## Proyectos descartados

- **Rhasspy 3** (`rhasspy/rhasspy3`, MIT, archivado en 2023): buen diseno, pero
  sin mantenimiento.
- **Mycroft/OVOS completo**: mucha superficie para un equipo de 2 nucleos y
  6,7 GiB; Nerivia necesita algo simple.
- **Porcupine**: buena deteccion de palabra clave, pero no es open source para
  uso general.
- **Asistentes "Jarvis" pequenos encontrados en GitHub** (varios con 0-5
  estrellas, Python + Ollama): utiles como lista de ideas, pero todos dependen
  de un LLM local que aqui no cabe. No se adopta codigo.

## Sobre el nombre "Nerivia"

El 31 de diciembre de 2026 se eligio **Nerivia** como nombre definitivo de la
asistente (antes se llamo **Nara**). "Nara" se cambio porque el usuario propuso
el nombre Nerivia, con "Ner" como huella de Nara y "via" como camino en latin.
Antes de Nara, "Eris" se habia descartado porque suena como "eres" en espanol y
porque ya existen proyectos de voz con ese nombre
(`x4ynul/Eris-AI-voice-assistant`, `kunsangg/eris-voice-assistant`,
`enricof64/eri`).

Proyectos que ya usaban nombres parecidos a Nerivia:

- `x4ynul/Eris-AI-voice-assistant` (Swift, Mac/Windows, 2 estrellas).
- `kunsangg/eris-voice-assistant` (Python, 1 estrella).
- `kolari/Nara2` (0 estrellas) y `eka0789/nerivia-voice` (0 estrellas).

La publicacion en GitHub se hara mas adelante. Cuando llegue el momento,
conviene usar un nombre de repo distintivo, por ejemplo `nerivia-linux` o
`nerivia-voice`, manteniendo "Nerivia" como nombre de la asistente. Antes de publicar
hay que comprobar que el nombre de repo este libre.

## Ecosistema Blood

`awesome-blood` lista `blood-vad` y un agente Blood dentro de Mumbles, pero no
hay una asistente de voz de escritorio para Linux en Blood. Nerivia puede cubrir
ese hueco y presentarse en `awesome-blood` cuando tenga su primera release.
