# Prototipo de voz: responder a «Nerivia»

Prototipo mínimo para que Nerivia **responda cuando la llaman por voz**. Vive en
la rama `prototipo/voz` y todavía no se ha fusionado a `main`. Ya se probó en
vivo con voz humana real (micrófono de audífonos con cable) el 31-12-2026.

## Qué hace

1. El helper `tools/nerivia_voice.py` captura el micrófono con `pw-record`
   (PCM s16 mono a 16 kHz, sin guardar audio). Al arrancar descarta los
   bloques iniciales saturados (calibración de hasta 8 s) antes de alimentar
   a Vosk: algunos micrófonos, como los audífonos con cable, saturan el ADC
   durante 2–4 s al abrirse.
2. Vosk escucha en continuo con una gramática de frases de dos palabras
   (`oye neri`, `hola neri`, `hey neri`), competidores parecidos y `[unk]`.
   «nada» no está entre los competidores: con voz real Vosk confundía «neri»
   con «nada» y se perdían las llamadas; Whisper sigue siendo el verificador.
3. Si Vosk propone un candidato, el helper verifica la ventana reciente con
   Whisper `tiny` y envía un evento JSONL al núcleo Blood.
4. **Blood decide**: `src/wake.blood` exige la frase de wake como palabras
   seguidas (`neri` a secas no despierta) y `src/voz.blood` elige la respuesta.
5. Blood manda `{"cmd":"say","text":"..."}` al helper; Piper sintetiza un WAV
   temporal, `pw-play` lo reproduce y el WAV se borra al terminar. Después de
   hablar, el helper descarta el audio acumulado, borra el histórico y suprime
   la entrada entre 0,8 y ~1,5 s para no despertarse con su propia voz.

El helper no decide frases ni acciones: solo convierte voz en eventos y texto
en voz. El comportamiento se puede probar sin micrófono con `blood test`.

## Comandos

```sh
cd ~/nerivia
export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"

blood test
blood run -- wake "Oye Neri"          # wake: oye neri / respuesta: ¿Sí? Dime.
blood run -- wake "Oye nada"          # sin wake
blood run -- mic                      # 3 s de micrófono: RMS y pico en dBFS
blood run -- run                      # escuchar de verdad; di «Oye Neri»
blood run -- run --debug              # además muestra calibración, nivel y Vosk
blood run -- diagnose                 # 6 s: niveles por bloque, Vosk y Whisper
```

### Micrófono y audífonos

En este Acer Aspire A315-42 el **micrófono interno no capta sonido** (se
midió plano en −34,4 dBFS durante 15 s de aplausos). El micrófono de los
audífonos con cable sí funciona; para seleccionarlo y dejar margen sin
saturación:

```sh
pactl set-source-port alsa_input.pci-0000_05_00.6.analog-stereo \
  analog-input-headset-mic
wpctl set-volume @DEFAULT_SOURCE@ 0.45
pactl list sources | grep -E 'Active Port|analog-input'
```

Si se desconectan y reconectan los audífonos, PipeWire puede volver al
micrófono interno; hay que revisar que `Active Port` siga siendo
`analog-input-headset-mic` (o elegirlo en la configuración de sonido). La
salida por audífonos (`analog-output-headphones`) fue la que permitió oír la
respuesta de Nerivia.

Si `run` no reconoce la voz, `diagnose` sirve para separar micrófono,
reconocimiento y verificación:

```sh
# Habla durante los 6 s: primero silencio, luego «Oye Neri» y calla.
blood run -- diagnose --seconds 6 --save /tmp/opencode/nerivia-voz/mi-voz.wav
blood run -- diagnose --input-wav /tmp/opencode/nerivia-voz/mi-voz.wav
blood run -- diagnose --seconds 6 --verify-model base
```

`--save` es opcional y guarda el WAV fuera del repositorio para repetir el
diagnóstico sin volver a grabar; sin `--save` no se conserva el audio.

`nerivia run` acepta opciones para el helper, por ejemplo:

```sh
blood run -- run --verify-model base  # verificación más lenta, si tiny falla
blood run -- run --target <nodo>      # elegir fuente de PipeWire
blood run -- run --voice es_ES-davefx-medium
```

Pruebas sin micrófono:

```sh
"$HOME/.local/share/nerivia/venv/bin/python" tools/test_nerivia_voice.py
"$HOME/.local/share/nerivia/venv/bin/python" tools/nerivia_voice.py speak --no-play "Hola"
blood test
```

Para probar el pipeline con un WAV en vez del micrófono:

```sh
"$HOME/.local/share/nerivia/venv/bin/python" tools/nerivia_voice.py listen \
  --input-wav /ruta/audio.wav --no-play
blood run -- run --input-wav /ruta/audio.wav --no-play
```

## Protocolo helper ↔ Blood

Eventos del helper por stdout (una línea JSON por evento):

```json
{"event":"ready","text":"","vosk":"","confidence":0.0,"message":"verify=tiny source=mic"}
{"event":"heard","text":"Oye Neri.","vosk":"oye neri","confidence":0.53,"message":"890 ms"}
{"event":"spoken","text":"¿Sí? Dime.","vosk":"","confidence":0.0,"message":"reproducido"}
{"event":"error","text":"","vosk":"","confidence":0.0,"message":"..."}
```

Órdenes de Blood por stdin:

```json
{"cmd":"say","text":"¿Sí? Dime."}
```

Al cerrarse stdin (por ejemplo, si Blood termina), el helper deja de escuchar
y cierra `pw-record`. Al terminar de hablar descarta el audio acumulado y
reinicia el reconocedor para no oírse a sí mismo.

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
- `tools/test_nerivia_voice.py`: normalización, gramática Vosk, WAV a 16 kHz,
  detección de saturación inicial y TTS sin reproducir, OK.
- **Micrófono interno (no funciona):** con la fuente `analog-input-internal-mic`
  se grabaron 15 s mientras el usuario aplaudía repetidamente; tras el clic
  inicial el nivel quedó plano en −34,4 dBFS (picos de ruido −20 dB), sin
  ningún aplauso. La ruta PipeWire estaba sin mute, volumen 1.00 y boost
  interno al máximo. El equipo es un Acer Aspire A315-42 con Realtek ALC255.
- **Micrófono de audífonos (funciona):** al cambiar a
  `analog-input-headset-mic` se captó voz real (RMS ≈ −12 dBFS con volumen
  1.00; se dejó el volumen de fuente en 0,45 para evitar saturación). Al abrir
  la captura el ADC satura 2–4 s (clips al 100 % y continua ±1) y luego se
  estabiliza; `_calibrate_live` descarta esos bloques y emite `ready` al
  terminar la calibración.
- **Gramática Vosk corregida:** con voz real (grabación de 56 s con el nombre
  anterior) y «nada» entre los competidores, Vosk devolvía `oye nada` en las 5
  llamadas y Blood nunca recibía candidato. Sin «nada» en la gramática, Vosk
  devolvió `oye nara` en las 5 llamadas de esa misma grabación; Whisper `tiny`
  transcribió `Oye Nara.` con confianza ≈ 0,55–0,63. La corrección se mantiene
  para `neri`.
- **Prueba en vivo con el nombre anterior Nara (31-12-2026):**
  `blood run -- run --debug` con micrófono de audífonos y salida por
  audífonos: `[helper] listo` → `[oido] Oye Nara. · vosk: oye nara ·
  confianza 0.5473` → `Nara: ¿Sí? Dime.` → `[voz] ¿Sí? Dime.`; el usuario
  confirmó que escuchó la respuesta por sus audífonos. También funcionó
  `Hola Nara.`; `hey nara` produjo el candidato Vosk pero Whisper transcribió
  `Nara, eh Nara.` y Blood lo rechazó (comportamiento conservador esperado).
- **Renombrado a Nerivia (1-1-2027):** paquete, namespace y binario Blood
  `nerivia`; wake `oye neri`, `hola neri`, `hey neri`; variables
  `NERIVIA_DATA`, `NERIVIA_VOICE`, `NERIVIA_VOICE_HELPER`; runtime
  `~/.local/share/nerivia` (se dejó `~/.local/share/nara` como enlace para no
  romper el venv) y repo `~/nerivia` (enlace `~/nara`). Se adoptó la
  `docs/FILOSOFIA.md` del ZIP entregado por el usuario.
- **Prueba en vivo con Nerivia (1-1-2027):** tres llamadas reales con «Oye
  Neri»; en las tres Vosk propuso `oye neri` y Whisper `tiny` verificó
  `Neri, hola Neri.` (confianza 0.58, 0.50 y 0.59); Blood aceptó y respondió
  `¿Sí? Dime.` las tres veces. El usuario confirmó que llamó tres veces: no
  hubo activaciones extra por su propia voz tras las respuestas.
- Prueba sintética con WAV de Piper (`es_ES-davefx-medium`, «Oye Nara»):
  Vosk propuso `oye nara`, Whisper `tiny` devolvió `Oye Nara.` (confianza
  heurística 0,53) y el flujo completo Blood + helper respondió «¿Sí? Dime.»
  en modo `--no-play`. Con el mismo sintetizador diciendo «Oye Neri» Whisper
  `tiny` devolvió `¡Ondien Neri!` y Blood lo rechazó: el audio sintético no
  sustituye la prueba con voz real.
- Con la voz `es_ES-sharvard-medium` el WAV sintético con el nombre anterior
  hizo que Whisper `tiny` devolviera `Nara Nara.` y Blood lo rechazó.
- `diagnose --input-wav` con el WAV sintético `es_ES-davefx-medium` («Oye
  Nara»): RMS −17,9 dBFS, pico −0,2 dBFS; Vosk libre `hoy tiene era`; Vosk con
  gramática `oye nara` (candidato sí); Whisper `tiny` `Oye Nara.` (confianza
  0,53).
- Al terminar las pruebas en vivo no quedaron procesos `nerivia_voice.py` ni
  `pw-record` colgados.

## Lo que falta

- Probar negativas reales: «oye nada», «hola clara», «oye neri» a media voz,
  con ruido y con música, para confirmar que Whisper no acepta falsos positivos
  al haber quitado «nada» de la gramática.
- Revisar el rechazo de `hey neri` (con el nombre anterior Whisper `tiny` oyó `Nara, eh Nara.`);
  probar `--verify-model base` o ajustar la normalización si se quiere cubrir
  esa variante.
- Mejorar la selección de fuente: al reconectar los audífonos PipeWire puede
  volver al micrófono interno roto; Nerivia podría avisar o elegir
  automáticamente la entrada que tenga señal.
- Investigar el micrófono interno del Acer (posible quirk `alc255-acer` del
  kernel o fallo físico) y confirmar si el altavoz interno funciona.
- Capturar una orden después del wake (en este prototipo solo responde).
- Integrar voz del dueño y la memoria cuando se cierren las decisiones del
  diseño.

**Soporte de modelo (otra versión):** la idea de añadir un backend de modelo
con probabilidades/algoritmos clásicos queda pospuesta; el formato no está
decidido y no se implementa en este prototipo. El núcleo Blood mantiene la
decisión separada del helper para poder enchufarlo más adelante.
