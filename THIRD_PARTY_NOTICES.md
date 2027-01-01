# Third-party notices

Nerivia se distribuye bajo MIT (ver `LICENSE`). Este archivo recoge las ideas,
sintaxis y patrones adaptados de otros proyectos.

## Codigo adaptado en `src/`

### Tracery

- Proyecto: https://github.com/galaxykate/tracery
- Licencia: Apache License 2.0
- Uso: idea de gramatica expansible con simbolos `#nombre#` y alternativas.
- Adaptacion: `src/nlg.blood` reimplementa la expansion en Blood y anade pesos
  por alternativa, variables de situacion y seleccion determinista por semilla.
- No se copio codigo fuente de Tracery.

### HassIL (Home Assistant Intent Language)

- Proyecto: https://github.com/home-assistant/hassil
- Licencia: Apache License 2.0
- Uso: sintaxis de plantillas de frase `(a|b)`, `[opcional]`, `{lista:slot}`,
  `<regla>`, listas comodin y emparejamiento de la frase completa.
- Adaptacion: `src/intents.blood` implementa un subconjunto en Blood con
  normalizacion de espanol, slots y comodin final `{*:slot}`.
- No se copio codigo fuente de HassIL.

## Patrones de proyectos que se integraran en `tools/`

### Mumbles

- Proyecto: https://github.com/Vyeche/Mumbles
- Licencia: MIT, Copyright (c) 2026 Jakub, Copyright (c) 2026 Vye
- Patrones: captura con `pw-record`, comprobacion de energia/silencio por RMS,
  filtro de alucinaciones tipicas de Whisper, carga de faster-whisper en local
  con `cpu_threads` limitado.
- Cuando se copie codigo o una adaptacion sustancial, se incluira el aviso de
  copyright MIT en los archivos afectados.

### blood-vad

- Proyecto: https://github.com/y0u-0/blood-vad
- Licencia: MIT, Copyright (c) 2026 blood-vad contributors
- Uso previsto: VAD Silero en Blood para detectar el final de la orden.

## Programas externos (no enlazados)

| Programa | Licencia | Enlace |
|---|---|---|
| Vosk | Apache-2.0 | https://github.com/alphacep/vosk-api |
| faster-whisper | MIT | https://github.com/SYSTRAN/faster-whisper |
| CTranslate2 | MIT | https://github.com/OpenNMT/CTranslate2 |
| Piper (piper1-gpl) | GPL-3.0-or-later | https://github.com/OHF-Voice/piper1-gpl |
| OpenCode | MIT | https://github.com/anomalyco/opencode |
| PipeWire | MIT | https://gitlab.freedesktop.org/pipewire/pipewire |
| Blood | MIT | https://github.com/anomalyco/blood |

Los modelos de voz descargados (Whisper, Vosk, Piper) tienen sus propias
licencias; consulte cada origen antes de redistribuirlos.

## Logotipos y gráficos

- `assets/blood.svg`: logo de [Blood](https://github.com/anomalyco/blood), proyecto
  bajo licencia MIT. Se usa para identificar el lenguaje en que esta escrita Nerivia.
- `assets/svg/banner.svg` y `assets/svg/progress.svg`: graficos propios de Nerivia, bajo MIT.
