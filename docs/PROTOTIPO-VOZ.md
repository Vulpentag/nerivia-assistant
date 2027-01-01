# Prototipo de voz: responder a «Nara»

Prototipo mínimo para que Nara **responda cuando la llaman por voz**. Vive en
la rama `prototipo/voz` y todavía no se ha fusionado a `main`: falta probarlo
con voz humana real.

## Qué hace

1. El helper `tools/nara_voice.py` captura el micrófono con `pw-record`
   (PCM s16 mono a 16 kHz, sin guardar audio).
2. Vosk escucha en continuo con una gramática de frases de dos palabras
   (`oye nara`, `hola nara`, `hey nara`), competidores parecidos y `[unk]`.
3. Si Vosk propone un candidato, el helper verifica la ventana reciente con
   Whisper `tiny` y envía un evento JSONL al núcleo Blood.
4. **Blood decide**: `src/wake.blood` exige la frase de wake como palabras
   seguidas (`nara` a secas no despierta) y `src/voz.blood` elige la respuesta.
5. Blood manda `{"cmd":"say","text":"..."}` al helper; Piper sintetiza un WAV
   temporal, `pw-play` lo reproduce y el WAV se borra al terminar.

El helper no decide frases ni acciones: solo convierte voz en eventos y texto
en voz. El comportamiento se puede probar sin micrófono con `blood test`.

## Comandos

```sh
cd ~/nara
export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"

blood test
blood run -- wake "Oye Nara"          # wake: oye nara / respuesta: ¿Sí? Dime.
blood run -- wake "Oye nada"          # sin wake
blood run -- mic                      # 3 s de micrófono: RMS y pico en dBFS
blood run -- run                      # escuchar de verdad; di «Oye Nara»
blood run -- diagnose                 # 6 s: niveles por bloque, Vosk y Whisper
```

Si `run` no reconoce la voz, `diagnose` sirve para separar micrófono,
reconocimiento y verificación:

```sh
# Habla durante los 6 s: primero silencio, luego «Oye Nara» y calla.
blood run -- diagnose --seconds 6 --save /tmp/opencode/nara-voz/mi-voz.wav
blood run -- diagnose --input-wav /tmp/opencode/nara-voz/mi-voz.wav
blood run -- diagnose --seconds 6 --verify-model base
```

`--save` es opcional y guarda el WAV fuera del repositorio para repetir el
diagnóstico sin volver a grabar; sin `--save` no se conserva el audio.

`nara run` acepta opciones para el helper, por ejemplo:

```sh
blood run -- run --verify-model base  # verificación más lenta, si tiny falla
blood run -- run --target <nodo>      # elegir fuente de PipeWire
blood run -- run --voice es_ES-davefx-medium
```

Pruebas sin micrófono:

```sh
"$HOME/.local/share/nara/venv/bin/python" tools/test_nara_voice.py
"$HOME/.local/share/nara/venv/bin/python" tools/nara_voice.py speak --no-play "Hola"
blood test
```

Para probar el pipeline con un WAV en vez del micrófono:

```sh
"$HOME/.local/share/nara/venv/bin/python" tools/nara_voice.py listen \
  --input-wav /ruta/audio.wav --no-play
blood run -- run --input-wav /ruta/audio.wav --no-play
```

## Protocolo helper ↔ Blood

Eventos del helper por stdout (una línea JSON por evento):

```json
{"event":"ready","text":"","vosk":"","confidence":0.0,"message":"verify=tiny source=mic"}
{"event":"heard","text":"Oye Nara.","vosk":"oye nara","confidence":0.53,"message":"890 ms"}
{"event":"spoken","text":"¿Sí? Dime.","vosk":"","confidence":0.0,"message":"reproducido"}
{"event":"error","text":"","vosk":"","confidence":0.0,"message":"..."}
```

Órdenes de Blood por stdin:

```json
{"cmd":"say","text":"¿Sí? Dime."}
```

Al cerrarse stdin (por ejemplo, si Blood termina), el helper deja de escuchar
y cierra `pw-record`. Mientras habla, corta la captura y la reinicia después
para no oírse a sí mismo.

## Privacidad y límites

- Todo es local: sin red, sin nube, sin LLM y sin GPU.
- No se guardan grabaciones del micrófono; la ventana de audio vive en memoria.
- El WAV de la voz de respuesta es temporal y se borra siempre.
- Solo responde a su nombre; no ejecuta órdenes, no abre apps y no usa shell.
- Vosk, Whisper y Piper son modelos externos pequeños; el núcleo que decide es
  Blood. El filtro de voz del dueño ([VOZ-DUENO.md](VOZ-DUENO.md)) todavía no
  está implementado.

## Resultados medidos (31-12-2026)

- `blood check` OK, `blood lint` 0 avisos, `blood test` 19/19 (13 anteriores +
  4 de wake + 2 de voz).
- `tools/test_nara_voice.py`: normalización, gramática Vosk, WAV a 16 kHz y TTS
  sin reproducir, OK.
- Micrófono del portátil (`blood run -- mic`): la fuente predeterminada de
  PipeWire es la entrada analógica Ryzen, volumen 1.00; 2 s dieron RMS
  −27,3 dBFS y pico −13,2 dBFS; 3 s dieron RMS −27,0 dBFS y pico −11,6 dBFS.
  Hay señal; falta confirmar voz humana hablando.
- Prueba sintética con WAV de Piper (`es_ES-davefx-medium`, «Oye Nara»):
  Vosk propuso `oye nara`, Whisper `tiny` devolvió `Oye Nara.` (confianza
  heurística 0,53) y el flujo completo Blood + helper respondió «¿Sí? Dime.»
  en modo `--no-play`.
- Con la voz `es_ES-sharvard-medium` el mismo WAV sintético hizo que Whisper
  `tiny` devolviera `Nara Nara.` y Blood lo rechazó: el audio sintético no
  sustituye la prueba con voz real. Si el wake real falla con `tiny`, probar
  `--verify-model base`.
- Arranque en vivo del helper con micrófono real: `ready` sin errores; al
  terminar Blood no quedaron procesos `nara_voice.py` ni `pw-record` colgados.
- `diagnose --input-wav` con el WAV sintético `es_ES-davefx-medium` («Oye
  Nara»): RMS −17,9 dBFS, pico −0,2 dBFS; Vosk libre `hoy tiene era`; Vosk con
  gramática `oye nara` (candidato sí); Whisper `tiny` `Oye Nara.` (confianza
  0,53). El comando funciona de punta a punta; falta la grabación humana.

## Lo que falta

- Probar con voz humana real: «Oye Nara», «Hola Nara», «Hey Nara» y frases
  parecidas que no deben activar. Primero `blood run -- diagnose --seconds 6
  --save /tmp/opencode/nara-voz/mi-voz.wav` para ver si suben los niveles, si
  Vosk propone candidato y si Whisper transcribe la frase.
- Ajustar umbrales/verificador con esas grabaciones y medir latencia real.
- Capturar una orden después del wake (en este prototipo solo responde).
- Integrar voz del dueño y la memoria cuando se cierren las decisiones del
  diseño.

**Soporte de modelo (otra versión):** la idea de añadir un backend de modelo
con probabilidades/algoritmos clásicos queda pospuesta; el formato no está
decidido y no se implementa en este prototipo. El núcleo Blood mantiene la
decisión separada del helper para poder enchufarlo más adelante.
