# Nerivia — Diseño completo del proyecto

| Campo | Valor |
|---|---|
| Documento | Diseño técnico y de producto (fuente de verdad de la conversación) |
| Versión | 0.3 — 31 de diciembre de 2026 |
| Estado | Fase 0 completada; prototipo Python y experimentos de voz/gestos en curso; fases 1–5 propuestas |
| Código | `~/nerivia` · https://github.com/Vulpentag/nerivia-assistant |
| Nombre | **Nerivia** (decidido, ver §4) |
| Publicación | Público en GitHub como `Vulpentag/nerivia-assistant` (1-1-2027), licencia MIT |

> **Nota de transparencia.** Este documento está escrito para que una persona o
> una IA puedan entender el proyecto y continuarlo sin reconstruir la
> conversación desde cero. No contiene instrucciones ocultas ni pide ignorar
> reglas. Distingue de forma explícita lo **hecho y medido** de lo
> **propuesto**. Si algo aquí contradice al código o a una medición nueva,
> manda el código/medición y hay que actualizar este documento.

**Documentos relacionados:** [FILOSOFIA.md](FILOSOFIA.md) (principios),
[MATEMATICAS.md](MATEMATICAS.md) (algoritmos y límites),
[PARA-IA.md](PARA-IA.md) (guía de entrada), [VOZ-DUENO.md](VOZ-DUENO.md)
(voz del dueño), [OSS.md](OSS.md),
[THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) y
[prototipo/nerivia_mono.py](../prototipo/nerivia_mono.py) (boceto Python de ELIZA,
crisis y Thompson; no es el núcleo Blood).

---

## 0. Cómo usar este documento

Protocolo de trabajo para personas y para IAs:

1. Leer §1 (resumen), §3 (estado real) y la sección del módulo o fase que se
   vaya a tocar antes de escribir código.
2. No asumir que lo marcado como **Propuesto** existe: comprobar el código.
3. Antes de dar una tarea por terminada:
   - `blood check`, `blood test` y `blood lint` deben pasar;
   - actualizar la tabla de estado (§3 y §16) y, si cambia una decisión, el
     registro de decisiones (§19).
4. No introducir un LLM, una red neuronal ni un servicio en la nube sin una
   decisión explícita del usuario. La gracia del proyecto es lograr la
   sensación de IA con algoritmos clásicos y locales.
5. No crear archivos de modelo, `venv` ni binarios dentro del repo. Viven en
   `~/.local/share/nerivia/` (ver §15).
6. No ejecutar comandos de shell arbitrarios dictados por voz.
7. Si se pregunta a la asistente si es humana o una IA, responde con la verdad
   (§7.9).
8. Si Nerivia no sabe algo, lo dice explícitamente y pide que se lo enseñen; lo
   aprendido se guarda para próximas veces (§7.12).
9. La cámara está apagada por defecto y no se guardan imágenes: el modo
   gestual es un experimento opcional (§6.5).

Leyenda de estado: **Hecho** = existe y pasa tests · **Medido** = probado en
este equipo · **Propuesto** = diseñado, aún sin código · **Abierto** = requiere
decisión del usuario.

---

## 1. Resumen

**Nerivia** es una asistente de voz local para Linux escrita en **Blood**. No es
un modelo de lenguaje: es un sistema de órdenes deterministas, memoria local y
un **núcleo probabilístico** de algoritmos clásicos que se comporta como una
IA pequeña que escucha, recuerda, se adapta al usuario y conversa de forma
reflexiva.

Objetivo de experiencia:

- Detectar la palabra clave sin nube (p. ej. «oye Neri»).
- Entender órdenes habladas en español: abrir aplicaciones, abrir OpenCode y
  dictarle una tarea de código, continuar una sesión, recordar acciones.
- Responder con voz local (Piper), combinando plantillas fijas con frases
  generadas por gramática y seleccionadas con pesos aprendidos.
- **Aprender de forma acumulativa y visible**: alias de apps, vocabulario,
  intenciones, respuestas preferidas, estilo y hábitos.
- **Decir «no sé» y aprender de ello**: cuando no conoce una app, una orden o
  un dato, lo admite y pide que se lo enseñen; lo enseñado se guarda y se usa
  después (§7.12).
- **Modo música y modo gestual (experimento opcional, apagado por defecto)**:
  dos aplausos para bajar la música y escuchar una orden; solo si hace falta,
  la cámara confirma un gesto (palma abierta o «T»). Sin guardar imágenes
  (§6.5).
- Parecerse a una IA sin serlo: efecto ELIZA, recuperación de memoria por
  similitud, router de especialistas, probabilidades y decodificación por
  puntuación. Sin GPU, sin LLM, sin entrenamiento pesado.
- Ser open source (MIT) y estar publicada en GitHub, aportando una pieza útil
  al ecosistema Blood.

La idea nace de una frustración previa con asistentes locales basadas en IA:
demasiado pesadas y frágiles para este equipo. Aquí el camino crítico es
ligero, explicable y determinista; lo probabilístico se usa para desambiguar,
recordar y adaptar, no para alucinar.

---

## 2. Objetivos, no objetivos y principios

### 2.1 Objetivos

| # | Objetivo | Cómo se comprueba |
|---|---|---|
| O1 | Escuchar la palabra clave y una orden en español | Prueba con voz real en §17 |
| O2 | Ejecutar acciones locales seguras (apps, OpenCode, continuar sesión) | Tests de acciones + prueba real |
| O3 | Responder con voz local en pocos segundos | Presupuesto de latencia §6.4 |
| O4 | Aprender alias, intenciones y respuestas del uso diario | Tests de aprendizaje §12.3 |
| O5 | Sostener charla reflexiva breve sin inventar datos | Batería de frases §17 |
| O6 | Ser ligero para Athlon 300U / 6,7 GiB | Medidas de §3.2 y §17 |
| O7 | Ser local, privada, auditable y borrable | JSON legible + comando «olvida» |
| O8 | Publicar en GitHub con documentación y licencias claras | Fase 5 |

### 2.2 No objetivos (por ahora)

- No es un LLM ni un asistente de conocimiento general. Si no sabe algo
  factual, lo dice.
- No usa nube, telemetría ni claves de API para su núcleo.
- No ejecuta código arbitrario por voz ni instala paquetes sin confirmación.
- No inyecta texto en ventanas (Wayland sin `wtype`/`ydotool`); para código se
  usa `opencode run`.
- No entrena redes neuronales ni hace backpropagation.
- No finge ser humana.
- No depende de `ffmpeg`, `arecord`, `cmake`, `notify-send` ni `sudo` para
  funcionar.
- No usa la cámara por defecto ni graba imágenes o vídeo: el modo gestual es
  un experimento opcional y apagado por defecto (§6.5).

### 2.3 Principios de diseño

1. **Local primero**: audio, texto y memoria no salen del equipo.
2. **Determinista para actuar, probabilístico para entender y hablar**: las
   acciones peligrosas no dependen de una probabilidad difusa.
3. **Explicable**: cada decisión deja rastro (probabilidades, features,
   variante elegida, recompensa). Los datos están en JSON/JSONL legibles.
4. **Aprende con permiso**: los alias se guardan tras confirmación; las
   sugerencias de hábitos nunca se ejecutan solas.
5. **Honesto**: «soy un programa con reglas y memoria, no una persona».
6. **Seguro por defecto**: lanzador de apps sin shell; confirmación ante baja
   confianza; sin `--auto` en OpenCode por defecto.
7. **Ligero**: CPU de 2 núcleos, modelos pequeños, sin GPU.
8. **Abierto**: licencias y atribuciones claras; adaptaciones reescritas en
   Blood.

---

## 3. Estado actual (31 de diciembre de 2026)

### 3.1 Hecho y verificado

| Área | Qué existe | Estado |
|---|---|---|
| Repo Blood | `~/nerivia` con `package.blood` (`nerivia` 0.0.1, entry `nerivia.main`), `main.blood` | Hecho |
| `src/intents.blood` | Plantillas `(a|b)`, `[opcional]`, `{lista:slot}`, `<regla>`, `{*:slot}` final; normalización español; `Engine.match_text` | Hecho, 7 tests |
| `src/nlg.blood` | Gramática `#simbolo#`, alternativas ponderadas, variables, RNG determinista, `render_for` con fallback `situacion → prefijo → generico` | Hecho, 6 tests |
| `src/wake.blood` | Wake `oye neri` / `hola neri` / `hey neri` como palabras seguidas; `neri` a secas y frases parecidas no activan; devuelve frase y resto normalizado | Hecho, 4 tests |
| `src/voz.blood` | Gramática de respuestas habladas (`¿Sí? Dime.`, `Dime.`, `¿Sí?`, `Te escucho.`) y `response_for` | Hecho, 2 tests |
| CLI | `blood run -- parse`, `say`, `wake`, `mic` y `run` | Hecho |
| Helper de voz | `tools/nerivia_voice.py`: `pw-record`, Vosk candidato, Whisper `tiny`, eventos JSONL, `say` con Piper + `pw-play`, `mic-check`; sin guardar audio | Hecho; probado en vivo con voz humana real |
| Pruebas de voz | `tools/test_nerivia_voice.py` (normalización, gramática, WAV, TTS sin reproducir) y flujo sintético Blood + helper | OK |
| Calidad | `blood check` OK, `blood test` 121/121; `blood lint` con avisos conocidos (exports sin cablear y clones innecesarios) | Medido |
| Toolchain | Blood 0.0.27 en `~/.blood`; uv 0.14.0 en `~/.local/bin`; PATH en `~/.bashrc` | Hecho |
| Runtime Python | Python 3.12.16 en `~/.local/share/nerivia/venv` con `vosk`, `faster-whisper`, `piper-tts` | Hecho |
| Modelos | Vosk es pequeño, Whisper `tiny`/`base`/`small`, voces Piper `es_ES-davefx-medium` y `es_ES-sharvard-medium` en `~/.local/share/nerivia/models/` | Hecho |
| Instalación | `scripts/setup-tools.sh` sin `sudo`; probado en modo idempotente | Hecho |
| Documentación | `README.md`, `docs/OSS.md`, `THIRD_PARTY_NOTICES.md`, este documento, `docs/FILOSOFIA.md`, `docs/MATEMATICAS.md`, `docs/PARA-IA.md`, `docs/VOZ-DUENO.md` | Hecho |
| Prototipo Python | `prototipo/nerivia_mono.py` (ELIZA, crisis y Thompson) y `prototipo/test_nerivia.py`; no es el núcleo Blood | Hecho; pruebas OK |
| Prototipo de núcleo | `src/features.blood`, `src/classifier.blood`, `src/router.blood`, `src/reflection.blood`, `src/memoria.blood`, `src/crisis.blood`, `src/nucleo.blood` y CLI `nerivia nucleo`; ver [NUCLEO.md](NUCLEO.md) | Prototipo verde; crisis portada; memoria RAM + JSONL en CLI |
| Memoria persistente | `src/memoria_disco.blood` + CLI `nerivia memoria`; JSONL + esquema, permisos 600, correcciones/borrado append-only; conectada al núcleo y chat de CLI; ver [MEMORIA.md](MEMORIA.md) | Prototipo verde; conectada en CLI; perfil separado en `profile.json`; compactación, poda determinista por antigüedad/baja importancia y búsqueda en disco con respaldo por coseno (similitud lexical) |
| Conocimiento enseñado | `src/knowledge.blood` + CLI `nerivia conocimiento`; `knowledge.jsonl` + esquema, permisos 600, flujo «no sé → enséñame» en el chat, corrección/borrado append-only desde CLI y borrado total confirmado; ver [CONOCIMIENTO.md](CONOCIMIENTO.md) | Prototipo verde; 4 pruebas; solo hechos |
| Perfil y alias | `src/profile.blood` + CLI `nerivia perfil`; `profile.json` permisos 600, flujo «¿Qué aplicación es?» en el chat; ver [PERFIL.md](PERFIL.md) | Prototipo verde; 2 pruebas; sin lanzador real de apps |
| Órdenes enseñadas | `src/orders.blood` + CLI `nerivia ordenes`; `orders.jsonl` permisos 600, «cuando te diga X, abre Y|continúa»; ver [ORDENES.md](ORDENES.md) | Prototipo verde; solo `abrir_app`/`continuar` |
| Lanzador de apps | `src/launcher.blood` + CLI `nerivia apps`; `apps.json` permisos 600, lista cerrada, sin shell, confirmación `sí/no`; ver [APPS.md](APPS.md) | Prototipo verde; binarios en `/bin`, `/usr/bin`, `/usr/local/bin`; sin `.desktop` ni voz |
| Grabación de voz | `tools/record_voice.py`: 20 llamadas + 20 frases parecidas, en silencio y con música; WAV 16 kHz mono fuera del repo | Hecho; prueba corta OK |
| Git | Repo local inicializado; `main` con docs y prototipo; ramas de experimentos | Hecho |
| Licencia | `LICENSE` MIT | Hecho |
| Nombre y rutas | Proyecto renombrado de Nara a Nerivia: paquete `nerivia`, namespace `nerivia`, repo `~/nerivia`, runtime `~/.local/share/nerivia` (31-12-2026) | Hecho |
| Publicación | Repo público en GitHub `Vulpentag/nerivia-assistant` con licencia MIT, descripción, temas y README con portada (1-1-2027) | Hecho |

### 3.2 Medido en este equipo

| Medición | Resultado |
|---|---|
| Captura de micrófono con `pw-record` | Funciona: 61 430 bytes en 2 s a 16 kHz mono s16; prueba reciente con señal (RMS 328,7, pico 1486) |
| Micrófono del portátil con `nerivia mic` (31-12-2026) | Fuente predeterminada: Ryzen HD Audio analógica, volumen 1.00; 2 s → RMS −27,3 dBFS, pico −13,2 dBFS; 3 s → RMS −27,0 dBFS, pico −11,6 dBFS; hay señal, falta confirmar voz humana |
| `parecord` | No fiable aquí (0 bytes con `--raw`, solo cabecera con WAV): descartado |
| Vosk, gramática de 2 palabras (nombre anterior Eris) | ~40–150 ms; sin falsos positivos en los distractores sintéticos probados |
| Vosk, una sola palabra (nombre anterior Eris) | Falsos positivos con «eres» y «Abre OpenCode…» (incluso confianza 1,0): descartado |
| Vosk con «Nerivia» (audio sintético) | «Oye Neri», «Hola Neri» y «Hey Neri» exactas en 34–45 ms; sin embargo, la gramática forzada convierte «Oye, abre el navegador» y «Oye, nada» en «oye neri» (confianza 0,97–1,0); «Nerivia» suelto no pasa el filtro de frase exacta |
| Whisper `tiny` como verificador de wake (audio sintético) | Reconoce «Oye Neri» y descarta «Oye, abre el navegador», pero confunde «Oye, nada» con «Oye Neri»; no basta como única verificación, calibrar con voz real |
| Whisper `tiny` | ~1,2 s («Abre Firefox») / ~1,3 s (frase larga); falla nombres sin ayuda |
| Whisper `base` | ~2,3 s / ~2,6 s; acierta con `initial_prompt` + `hotwords` |
| Whisper `small` | ~8,3–8,8 s; no compensa en este CPU |
| Vosk con competidores + `[unk]` (audio sintético, 2 voces) | Mismos competidores y audios: mover `[unk]` de posición no cambió ninguna de 38 transcripciones; siguen falsos positivos («Oye, abre el navegador» → `oye neri` con davefx; «Hola, nada» → `hola neri` con davefx) |
| Cámara + MediaPipe (prueba exploratoria, 31-12-2026) | VGA WebCam 640×480 30 fps; abrir 0,83 s; iniciar GestureRecognizer 0,18 s; ~13 fps y ~1 núcleo de CPU; sin guardar imágenes |
| Piper | ~1,0 s frase corta / ~1,5 s frase larga; sin `ffmpeg` |
| Tamaño en disco | venv ~450 MB; modelos: Piper 134 MB, Vosk 58 MB, Whisper 680 MB |
| Equipo | PikaOS 4, kernel 7.4, Wayland, AMD Athlon 300U (2C/4T), 6,7 GiB RAM, 39 GiB libres, GPU Vega integrada |

**Importante:** las pruebas de STT/wake se hicieron con audio sintético de
Piper, no con voz humana ni con el micrófono en uso real. La captura del
micrófono sí se probó, pero el reconocimiento con voz real está pendiente.

### 3.3 Lo que todavía no existe

- Helper de voz (`tools/nerivia_voice.py`): el prototipo ya está en `main`
  (captura, wake, verificación, TTS y protocolo JSONL); faltan el dictado de
  órdenes y el daemon.
- Wake con voz real: probado con «Oye Neri» en tres llamadas y con el nombre
  anterior; faltan negativas con ruido/música y «hey neri» con voz real.
- Soporte de modelo: idea para otra versión; formato sin decidir, no
  implementado. Solo se considerará tras una prueba de rendimiento del
  proyecto con un mes de uso real.
- Modo música y modo gestual (§6.5): solo diseño y experimento en rama aparte;
  no existe integración con el daemon.
- Núcleo probabilístico completo: hay prototipo en Blood de `features`,
  `classifier`, `router`, `memory` (RAM + JSONL en CLI con búsqueda por
  similitud), `reflection`, `crisis`, `knowledge` para hechos enseñados,
  `audit` para registro de acciones ([NUCLEO.md](NUCLEO.md),
  [CONOCIMIENTO.md](CONOCIMIENTO.md)); faltan `learner`, `style`, `dialogue`,
  perfil, olvido y calibración.
- Lanzador conectado a voz y entradas `.desktop`, puente con `opencode run` y
  carga de configuración TOML (el lanzador con lista cerrada ya existe en
  `src/launcher.blood`).
- Servicio systemd de usuario instalable (`scripts/install-service.sh`, ver
  [SERVICIO.md](SERVICIO.md)); falta el bucle de voz continuo validado y un
  subcomando `daemon` dedicado.
- Pruebas con voz real, con ruido y con el micrófono interno.
- Release v0.1 y publicación de ejemplos; el workflow de CI está preparado en
  `docs/ci-workflow.yml` pero aún no activo (ver [SERVICIO.md](SERVICIO.md)).

---

## 4. Nombre: Nerivia (decidido)

**Decisión (30-12-2026):** la asistente se llama **Nerivia**. En español se usa
con artículo femenino («Nerivia está lista», «se lo pedí a Nerivia»). «Eris» fue el
nombre de trabajo inicial y se descartó.

Motivos:

- «Eris» suena como «eres» en español y ya existían proyectos de voz con ese
  nombre (`x4ynul/Eris-AI-voice-assistant`, `kunsangg/eris-voice-assistant`,
  `enricof64/eri`).
- «Nerivia» es corta, poco común, fácil de pronunciar para el usuario y para el
  TTS, y no choca con palabras comunes del español.
- Se evaluaron también Alba (nombre común, muchos proyectos), Merope (tres
  sílabas, menos familiar para Vosk), Vera (choca con «verá»), Hestia (choque
  con Hestia Control Panel) y Nayra (demasiado parecida a Nerivia).

Renombrado realizado:

- Paquete Blood `nerivia`, entry `nerivia.main`, namespaces `nerivia.intents` y
  `nerivia.nlg`; CLI `nerivia parse` / `nerivia say`.
- Repo en `~/nerivia`; datos y modelos en `~/.local/share/nerivia/`; configuración
  prevista en `~/.config/nerivia/config.toml`; variable de entorno `NERIVIA_DATA`.
- Plantillas de ejemplo con `[oye] [nerivia]`; frases de wake iniciales:
  «oye Neri», «hola Neri», «hey Neri».

**Palabra clave: medido y pendiente.** Con audio sintético de Piper, Vosk
reconoció las tres frases de dos palabras en 34–45 ms. Sin embargo, la
gramática forzada de Vosk también devolvió «oye neri» para «Oye, abre el
navegador» y «Oye, nada» (confianza alta). Por eso el wake **no puede ser
solo Vosk**: se añade una verificación en dos etapas (§6.2) y, como solución
final, un modelo propio de openWakeWord cuando haya datos. La voz real del
usuario ya se probó con el micrófono de audífonos.

**Publicación:** el proyecto es open source (MIT) y está publicado en GitHub como
`Vulpentag/nerivia-assistant` desde el 1-1-2027. El nombre del repo es
distintivo (`nerivia-voice` ya existía con 0 estrellas) y «Nerivia» se mantiene
como nombre de la asistente.

---

## 5. Arquitectura general

### 5.1 Diagrama de sistema

```mermaid
flowchart LR
    U["Usuario"] -->|"voz"| MIC["Micrófono"]
    MIC --> PW["pw-record<br/>(PipeWire)"]
    PW --> HLP["Helper de voz<br/>tools/nerivia_voice.py"]
    HLP -->|"eventos JSONL"| CORE["Núcleo Blood<br/>nerivia run / nerivia daemon"]
    CORE -->|"speak / config JSONL"| HLP
    HLP --> VOSK["Vosk<br/>palabra clave"]
    HLP --> WHIS["faster-whisper base<br/>dictado"]
    HLP --> PIPER["Piper TTS"]
    PIPER --> PLAY["pw-play"]
    PLAY --> SPK["Altavoz"]
    CORE --> LG["intents + NLG<br/>(Blood)"]
    CORE --> PROB["Núcleo probabilístico<br/>features, NB, router, memoria, reflexión"]
    PROB --> MEM[("Memoria local<br/>JSON / JSONL")]
    CORE --> ACT["Acciones<br/>apps / OpenCode"]
    ACT --> APPS["Apps del escritorio"]
    ACT --> OC["opencode run<br/>sesión y proyecto"]
    CFG["~/.config/nerivia/config.toml"] --> CORE
    CFG --> HLP
```

### 5.2 Piezas y responsabilidades

| Pieza | Lenguaje | Responsabilidad | Por qué ahí |
|---|---|---|---|
| `nerivia` (núcleo) | Blood | Intenciones, NLG, clasificador, router, memoria, diálogo, decisión y orquestación | El proyecto quiere su núcleo en Blood; lógica auditable y tipada |
| Helper de voz (`tools/nerivia_voice.py`) | Python 3.12 | Captura con `pw-record`, wake con Vosk, dictado con faster-whisper, TTS con Piper + `pw-play`, filtros de audio | Las librerías de STT/TTS son Python; se aíslan como proceso auxiliar |
| OpenCode | Externo | Ejecutar tareas de código y mantener sesión | Ya instalado (v2.7.0) y con `opencode run --format json --session` |
| Apps del escritorio | Externo | Firefox, calculadora, terminal, etc. | Se lanzan directo, sin shell |
| Datos | JSON/JSONL/TOML | Configuración, memoria, pesos aprendidos | Legibles, editables y borrables por el usuario |

El helper **no decide**: solo convierte voz en eventos y texto en voz. El núcleo
Blood decide qué responder y qué acción ejecutar. Así el comportamiento de la
asistente se puede probar sin micrófono (`blood test`) y el audio se puede
cambiar sin tocar la lógica.

### 5.3 Modos de ejecución

| Comando (propuesto) | Uso |
|---|---|
| `nerivia parse "<frase>"` | Depurar intenciones y slots (ya existe) |
| `nerivia say <situacion> [app]` | Probar NLG (ya existe) |
| `nerivia run` | Bucle de voz en primer plano (fase 3) |
| `nerivia daemon` | Igual que `run`, pensado para systemd de usuario (fase 4) |
| `nerivia memory show` / `nerivia forget` | Inspeccionar o borrar lo aprendido (fase 2/4) |
| `nerivia helper-listen` / `nerivia helper-speak` | Pruebas manuales del helper (fase 3) |

---

## 6. Flujo de un turno de voz

### 6.1 Secuencia completa

```mermaid
sequenceDiagram
    actor U as Usuario
    participant H as Helper de voz
    participant C as Núcleo Blood
    participant S as Memoria y aprendizaje
    participant A as Acción (app / OpenCode)

    U->>H: "oye Neri, abre Firefox"
    H->>H: Vosk detecta frase de 2 palabras
    H->>H: captura hasta silencio (RMS/VAD)
    H->>H: Whisper base transcribe audio 16 kHz
    H-->>C: transcript + confianza + duración
    C->>S: normalizar, clasificar, recuperar contexto
    S-->>C: intención, slots, probabilidad
    alt Confianza alta
        C->>A: ejecutar (abrir app o opencode run)
        A-->>C: resultado
        C->>S: guardar episodio y señal de recompensa
        C-->>H: speak "Vale, abriendo Firefox."
    else Confianza media o ambigua
        C->>S: estado = esperando confirmación
        C-->>H: speak "¿Quieres decir que abra Firefox?"
        U->>H: "sí"
        H-->>C: transcript "sí"
        C->>A: ejecutar acción confirmada
        C-->>H: speak "Hecho, abriendo Firefox."
    else App desconocida
        C-->>H: speak "No conozco 'el visual'. ¿Qué aplicación es?"
        U->>H: "Visual Studio Code"
        H-->>C: transcript
        C->>S: guardar alias visual → vscode
        C->>A: abrir Visual Studio Code
        C-->>H: speak "Vale, lo recordaré."
    else No es una orden
        C->>S: recuperar recuerdos relevantes
        C-->>H: speak respuesta reflexiva o "no lo sé"
    end
    H->>H: Piper sintetiza WAV y pw-play lo reproduce
```

### 6.2 Pipeline de audio y palabra clave

1. `pw-record --rate 16000 --channels 1 --format s16` alimenta PCM al helper.
2. Vosk escucha en continuo con una gramática de frases de dos palabras.
   Además de las frases de wake (`oye neri`, `hola neri`, `hey neri`), conviene
   incluir **competidores** (`oye nada`, `hola nada`, `hey nada`, `oye clara`,
   `hola clara`, `hey clara`, …) y `[unk]`, porque una gramática cerrada
   fuerza cualquier «oye …» a «oye neri». En las pruebas sintéticas los
   competidores quitaron algunos falsos positivos, pero no todos, y mover
   `[unk]` de posición no cambió ninguna transcripción (31-12-2026). Vosk
   actúa como **detector candidato** (spotter), no como juez final.
3. **Verificación en dos etapas**: cuando Vosk devuelve una frase de la lista,
   el helper guarda el buffer de audio (ventana de ~1,5–2 s) y lo verifica con
   Whisper `tiny` (o `base` si se prefiere precisión) antes de despertar:
   - el texto verificado debe contener la frase de wake como palabras
     separadas (p. ej. «oye neri»), no como parte de otra frase;
   - si no la contiene, se descarta el candidato y se sigue escuchando;
   - si la contiene, se acepta el wake y se captura la orden.
   La verificación añade ~1,2 s solo cuando Vosk cree haber oído el wake. En
   las pruebas sintéticas `tiny` descartó «Oye, abre el navegador», pero
   confundió «Oye, nada» con «Oye Neri»: hay que calibrar con voz real y, si
   hace falta, usar `base` o un modelo openWakeWord propio. «Nerivia» a secas no
   despierta.
4. Al aceptar el wake:
   - se reproduce una respuesta breve («¿Sí?» / «Dime») o un tono corto;
   - se captura la orden hasta detectar silencio por RMS/VAD (p. ej. 600–900 ms
     de silencio) o hasta un máximo de ~8 s;
   - se descarta el audio si es silencio o si la energía es demasiado baja.
5. Se pasa el audio (PCM 16 kHz mono) a Whisper como array numpy `float32`.
   No se pasa ruta de archivo: faster-whisper 1.2.1 falla con `av` 19 al
   abrir archivos.
6. Durante la reproducción de la respuesta no se escucha (evita que el TTS se
   dispare a sí mismo). Barge-in (interrumpir hablando) queda para más adelante.
7. Futuro: sustituir Vosk + verificación por un modelo propio de openWakeWord
   si hay datos y tiempo; VAD Silero (`blood-vad`) para endpointing más fino.

### 6.3 Dictado y confianza

- Modelo por defecto: `faster-whisper` **base**, `int8`, CPU, 4 hilos,
  `language="es"`.
- `initial_prompt` en español con contexto: asistente para Linux, apps
  (Firefox, OpenCode), órdenes típicas.
- `hotwords`: nombre de la asistente, Firefox, OpenCode, Blood y alias
  aprendidos relevantes.
- `condition_on_previous_text=False` para evitar bucles/alucinaciones.
- Filtro de alucinaciones típicas en silencio o audio dudoso («gracias»,
  «suscríbete», «thank you», etc.) cuando la energía es baja.
- Confianza de STT (heurística provisional, calibrar con voz real):
  - alta: ≥ 0,75;
  - media: 0,55–0,75;
  - baja: < 0,55.
- Si la confianza es baja, el núcleo **no ejecuta**: pide confirmación o
  repetición. Para tareas de OpenCode la confirmación es obligatoria con
  confianza baja o prompt sospechosamente corto.

### 6.4 Presupuesto de latencia (medido con audio sintético)

| Etapa | Tiempo observado |
|---|---|
| Detección candidata de wake (Vosk) | 0,04–0,15 s tras la frase |
| Verificación de wake (Whisper `tiny`) | ~1,2 s solo si Vosk da un candidato (antes de capturar la orden) |
| Espera de silencio tras la orden | ~0,6–1,0 s (a calibrar) |
| Dictado Whisper `base` | 2,3–2,7 s |
| Núcleo Blood (intents + NLG + memoria) | objetivo < 0,01 s |
| Piper + `pw-play` | 1,0–1,5 s |
| **Total desde fin de la orden** | **~4–5,5 s** estimado |

`tiny` (~1,2 s) queda como opción rápida configurable; `small` está descartado
en este equipo. El wake efectivo puede tardar ~1,3 s (Vosk + verificación)
antes de pedir la orden; el total desde fin de la orden no cambia.

### 6.5 Modo música y modo gestual (experimento opcional)

**Estado: experimento opcional, apagado por defecto.** Vive en una rama
aparte y no forma parte del camino crítico ni de las fases 1–2. Surge de dos
ideas del usuario: llamar a Nerivia mientras suena música (algo en lo que los
asistentes comerciales suelen fallar) y pedir atención con un gesto de las
manos, como el «tiempo fuera» de los deportes.

**Objetivo:** bajar la música y escuchar una orden sin decir «oye Neri» a
gritos, y sin que la propia canción active a Nerivia.

**Etapa A — dos aplausos, sin cámara (primera a probar):**

1. El helper detecta dos aplausos separados por 0,15–1,0 s. Un solo aplauso
   no hace nada.
2. Si los oye, pausa o baja la música (preferiblemente solo el flujo de
   música, no todos los sonidos) y escucha durante unos segundos sin exigir
   «oye Neri».
3. Si hay orden, la procesa; si no dices nada, restaura la música.

Si las falsas activaciones son aceptables, no hace falta cámara para el caso
común. La cancelación de eco y una referencia del audio pueden atenuar los
aplausos que vienen de la propia música.

**Etapa B — cámara como confirmación (solo si la etapa A falla demasiado):**

```text
dos aplausos -> cámara 3 s -> gesto -> pausa -> orden -> restaurar música
```

- Tras los dos aplausos se abre la cámara hasta 3 s a 640×480 y se busca un
  gesto sostenido varios fotogramas; si no aparece, no se hace nada.
- **Gesto candidato:** se comparan **palma abierta** («alto», que MediaPipe
  GestureRecognizer ya incluye como `Open_Palm`) y **«T»** (una mano vertical
  y otra horizontal, como tiempo fuera). La «T» puede ser más difícil porque
  una mano tapa parte de la otra; se elige la que mida menos fallos.
- **Privacidad:** nada de imágenes ni vídeo en disco. Solo se mantienen
  landmarks en memoria y, si acaso, métricas numéricas sin imágenes. La
  cámara está apagada por defecto, se abre solo tras los aplausos, se cierra
  al terminar o vencer el tiempo, y su LED debe ser visible. Sin nube y sin
  reconocimiento de caras.

**Modo música (paralelo, también opcional):**

- La cancelación de eco de PipeWire (`libpipewire-module-echo-cancel`) puede
  usar la salida del sistema como referencia para atenuar la música en el
  micrófono; no se ha probado en este equipo.
- Si el usuario tiene una app que separa el audio por aplicación, puede
  servir como referencia por app y para pausar solo el reproductor de música.
- La música que sale de otro altavoz no se puede restar (no hay señal de
  referencia): ahí ayudarían el aislamiento de voz o los audífonos.
- Si «oye Neri» aparece en el audio que se está reproduciendo, se descarta
  como wake: es la canción. Tras un candidato se baja el volumen y se verifica
  la orden (y la voz del dueño, [VOZ-DUENO.md](VOZ-DUENO.md)).

**Qué debe medir el experimento (rama aparte):**

- tiempo en abrir la cámara y reconocer el gesto;
- aciertos con palma abierta frente a «T»;
- falsas activaciones durante una hora de música (aplausos de la canción o de
  otras personas);
- latencia desde el segundo aplauso hasta pausar la música;
- uso de CPU en el Athlon 300U;
- funcionamiento de noche o con poca luz y a la distancia de uso.

**Límites de seguridad:** el aplauso y el gesto solo piden atención. No
autorizan OpenCode, borrar memoria ni shell; esas acciones siguen necesitando
voz del dueño y confirmación con teclado o clic. Otra persona o un vídeo
pueden pausar la música: es una molestia, no una escalada de privilegios.

---

## 7. Núcleo probabilístico: «IA sin LLM»

La idea del usuario: en vez de reglas rígidas o un modelo pesado, que toda
decisión salga de probabilidades y de una arquitectura que **se parece** a la
de una IA (features, clasificador, router de especialistas, memoria tipo RAG,
decodificador, aprendizaje), pero con algoritmos clásicos baratos.

Base conceptual:

- **Efecto ELIZA** (Weizenbaum, 1966): las personas atribuyen comprensión a un
  programa que refleja frases y guarda contexto. Nerivia usa esa idea de forma
  consciente y honesta.
- **Naive Bayes + softmax** para intención, **feature hashing + coseno** para
  similitud, **exponential weights / bandido** para respuestas, **n-gramas**
  para estilo, **reglas ELIZA** para charla, **TF-IDF/coseno** para memoria.
- Sin redes neuronales, sin transformers, sin GPU, sin entrenamiento pesado.

### 7.1 Diagrama de datos de un turno

```mermaid
flowchart TD
    T["Texto del usuario (original + normalizado)"] --> F["Percepción<br/>tokens + features + vector hash 256"]
    T --> I["Plantillas exactas<br/>intención + slots"]
    F --> NB["Naive Bayes online<br/>+ softmax"]
    I --> CB["Combinar evidencias"]
    NB --> CB
    CB --> RT{"Router softmax<br/>de especialistas"}
    RT --> ORD["Orden: abrir_app / abrir_opencode / continuar"]
    RT --> MEMR["Memoria: recuerdos y preferencias"]
    RT --> CHAT["Charla reflexiva (ELIZA)"]
    RT --> UNK["No sé / pedir aclaración"]
    F --> RET["Recuperación<br/>coseno × recencia × importancia"]
    RET --> MEMR
    RET --> CHAT
    ORD --> DEC["Decodificador de respuesta<br/>gramática × pesos × estilo × novedad"]
    MEMR --> DEC
    CHAT --> DEC
    UNK --> DEC
    DEC --> OUT["Texto + id de variante elegida"]
    OUT --> LEARN["Recompensa y actualización"]
    LEARN --> NB
    LEARN --> WP["Pesos de respuesta"]
    LEARN --> MEMDB[("Episodios y perfil")]
    MEMDB --> RET
```

### 7.2 Equivalencias con una IA

| Pieza de una IA | En Nerivia | Técnica real |
|---|---|---|
| Embeddings | Vector hash de 256 dims por frase | Feature hashing FNV-1a con signo ±1 sobre palabras, bigramas y trigramas de caracteres; normalización L2 |
| Clasificador + softmax | Intención probable | Plantillas exactas + Naive Bayes multinomial online con suavizado de Laplace + softmax |
| Atención / RAG | Recuerdos relevantes | Similitud coseno entre vectores hash × decaimiento temporal × importancia |
| Mixture of Experts | Router de módulos | Softmax sobre `w · características`; expertos: orden, OpenCode, charla, memoria, desconocido |
| Decoder | Frase de respuesta | Gramática NLG ponderada + pesos aprendidos (bandido) + estilo del usuario (n-gramas) + penalización de repetición + muestreo |
| Backpropagation | Aprendizaje | Actualización de conteos NB, pesos exponenciales `w ← w · 2^(η·r)`, alias confirmados, refuerzo de memoria |
| Memoria de trabajo | Estado de diálogo | Máquina de estados + pregunta pendiente + última acción + sesión/proyecto activo |
| Memoria a largo plazo | Perfil + episodios | JSON/JSONL locales, legibles, con olvido y borrado |

### 7.3 Percepción (`src/text.blood`, `src/features.blood`)

- **Normalización** (compartida): minúsculas, sin acentos, sin puntuación,
  espacios colapsados. Se guarda también el texto original para slots,
  reflexión y prompts de OpenCode.
- **Tokens**: palabras normalizadas.
- **Features de texto** con prefijos legibles: `w:` palabra, `b:` bigrama de
  palabras, `c:` trigrama de caracteres de palabras con longitud ≥ 4.
- **Vector hash**: 256 dimensiones; cada feature activa una posición
  `fnv1a(feature) % 256` con signo `±1`; se normaliza a longitud 1. Sirve para
  similitud sin entrenamiento (tolera errores leves de STT: «firefoks» ≈
  «firefox»).
- **Similitud**: coseno entre vectores; distancia difusa adicional para alias
  de apps (prefijo `pkg/fuzzy`, a verificar disponibilidad en Blood 0.0.27).

### 7.4 Comprensión (`src/intents.blood`, `src/classifier.blood`)

Dos expertos votan y se combinan:

1. **Plantillas exactas** (`intents.blood`, ya existe): alta precisión; dan
   intención y slots de forma determinista. Si la plantilla coincide, se suma
   un bonus fuerte a esa intención en el logit combinado.
2. **Naive Bayes multinomial online** (propuesto):
   - clases = intenciones (`abrir_app`, `abrir_opencode`, `continuar`,
     `recordar`, `olvidar`, `charla`, `desconocido`, …);
   - se inicializa con frases generadas al expandir las plantillas (semilla);
   - `puntaje(c) = log P(c) + Σ log P(feature | c)` con suavizado de Laplace;
   - `P(c | frase) = softmax(puntaje)` (temperatura configurable);
   - se actualiza en línea tras cada confirmación/corrección del usuario.
3. **Resolución de slots** cuando gana NB sin plantilla exacta: buscar en el
   texto alias de apps/proyectos conocidos; si hay una coincidencia clara, se
   rellena el slot; si no, se pide aclaración.

Umbrales iniciales (provisionales, calibrar en pruebas):

| Condición | Acción |
|---|---|
| `P_top ≥ 0,80` y margen `≥ 0,25` sobre la segunda | Ejecutar (si la confianza de STT es alta) |
| `0,45 ≤ P_top < 0,80` o margen pequeño | Preguntar «¿Quieres decir que…?» o dar opciones |
| `P_top < 0,45` con evidencia de orden | «No entendí la orden» y reintentar |
| `P_top < 0,45` sin evidencia de orden | Router decide: charla, memoria o desconocido |

**Alias de apps desconocidas**: si la frase parece «abre X» pero X no está en
la lista:

- similitud coseno/difusa ≥ 0,78 → abrir la app más parecida (o confirmar si
  hay dos cercanas);
- 0,55–0,78 → «¿Te refieres a …?»;
- < 0,55 → «No conozco X. ¿Qué aplicación es?» → estado de aprendizaje de
  alias; al confirmar se guarda `X → app_id` y se añade X a los `hotwords` de
  Whisper.

### 7.5 Router de especialistas (`src/router.blood`)

Expertos: `orden`, `opencode`, `charla`, `memoria`/`conocimiento`,
`desconocido`.

Características de entrada (ejemplos):

- hay plantilla exacta (`has_template`);
- probabilidad máxima NB y margen con la segunda;
- es pregunta (signo `?` o inicio interrogativo);
- primera persona («me», «mi», «estoy», «quiero», «siento»);
- verbo de orden («abre», «lanza», «continua», «recuerda», «olvida»);
- pista de memoria («recuerdas», «ayer», «antes», «la última vez»);
- mención a OpenCode/proyecto/código;
- longitud de la frase.

```text
P(experto | x) = softmax(w_experto · x)
```

Los pesos `w` empiezan fijados a mano (p. ej. plantilla exacta empuja fuerte
`orden`/`opencode`; primera persona + pregunta sin verbo de orden empuja
`charla`; pista de memoria empuja `memoria`). Se pueden ajustar con el
resultado del turno (actualización lineal pequeña, `λ ≈ 0,02`, pesos
limitados). El router nunca debe robar una orden clara para convertirla en
charla: si hay evidencia de orden y la confianza es media, se confirma. El
experto de memoria consulta primero los conocimientos enseñados
(`knowledge.jsonl`); si no hay coincidencia suficiente, se activa el flujo
«no sé → enseñar» (§7.12).

### 7.6 Memoria (`src/memoria.blood`, `src/memoria_disco.blood`)

**Decisión de formato:** JSONL (un objeto JSON por línea) como fuente de verdad
+ JSON Schema para validar la estructura. **No** un JSON monolítico y **no** un
formato binario nuevo. Si más adelante hace falta velocidad, SQLite será un
índice reconstruible desde el JSONL, no un reemplazo.

Ubicación por defecto (override con `NERIVIA_MEMORIA` para pruebas):

```text
~/.local/share/nerivia/memoria.jsonl
~/.local/share/nerivia/memoria.schema.json
```

Por qué JSONL:

- Se escribe como append lógico: cada memoria es una línea nueva; una
  modificación no reescribe el archivo completo.
- Si falla una escritura, como mucho se pierde la última línea.
- Es legible y revisable con `less`, `jq`, Git o un editor.
- Encaja con la filosofía: memoria inspeccionable, corregible y borrable.
- Blood ya tiene soporte JSON; no añade dependencias raras.

#### Registro y campos

Tipos: `episodio`, `hecho`, `peso_aprendido`, `correccion` y `borrado`
(tombstone lógico para el borrado append-only). Ejemplos:

```jsonl
{"id":"ep_001","tipo":"episodio","timestamp":"2027-01-01T10:00:00-03:00","texto":"Abre Firefox, por favor","intencion":"abrir_app","app":"firefox","confianza":0.95,"importancia":0.8,"tags":["orden","app"],"version":1,"propietario":"usuario_local","write_mode":"owner_only"}
{"id":"hecho_001","tipo":"hecho","timestamp":"2027-01-01T10:05:00-03:00","clave":"navegador_preferido","valor":"firefox","fuente":"usuario_enseno","confianza":0.99,"version":1,"propietario":"usuario_local","write_mode":"owner_only"}
```

Campos obligatorios en cada línea: `id`, `tipo`, `timestamp` (ISO-8601),
`version` (≥ 1), `propietario` (`usuario_local`) y `write_mode`
(`owner_only`). Campos de contenido según el tipo:

- `episodio`: `texto`, `intencion`, `app`, `confianza`, `importancia`, `tags`.
- `hecho`: `clave`, `valor`, `fuente`, `confianza`, `tags`.
- `peso_aprendido`: `clave`, `valor` (peso), `version`.
- `correccion`: `apunta_a`, `campo`, `valor_anterior`, `valor_nuevo`,
  `revised_by` (`usuario_local`).
- `borrado`: `apunta_a`, `revised_by` (`usuario_local`).

El vector de 256 dimensiones no se guarda: se recalcula desde el texto para
mantener el archivo legible. El esquema se escribe junto al archivo de datos
(`memoria.schema.json`); el código valida los campos mínimos antes de escribir.

#### Permisos y regla «solo el usuario modifica»

Dos capas:

1. **Sistema de archivos:** `memoria.jsonl` y `memoria.schema.json` se crean y
   mantienen con `chmod 600` (solo el usuario dueño de Linux lee y escribe).
   Cada commit usa archivo temporal y reemplazo atómico con modo 600.
2. **Regla en el código:** antes de escribir se exige
   `write_mode == "owner_only"` y `propietario == "usuario_local"`; si no,
   error. Nerivia **añade** memorias nuevas automáticamente (episodios), pero
   **corregir o borrar** solo ocurre mediante comandos explícitos del usuario
   local (`memoria corregir`, `memoria borrar`).

Las correcciones **no reescriben** la línea original: se añade una línea nueva
`tipo: "correccion"` que apunta al `id` original. El borrado añade una línea
`tipo: "borrado"` que apunta al id; el historial se conserva. Al listar o
buscar se aplican las correcciones y se ocultan los borrados, sin tocar el
archivo fuente.

```jsonl
{"id":"correccion_001","tipo":"correccion","timestamp":"2027-01-01T11:00:00-03:00","apunta_a":"hecho_001","campo":"valor","valor_anterior":"firefox","valor_nuevo":"librewolf","revised_by":"usuario_local","write_mode":"owner_only"}
```

#### Comandos de usuario

```sh
blood run -- memoria listar
blood run -- memoria buscar "firefox"
blood run -- memoria hecho "navegador_preferido" "firefox"
blood run -- memoria episodio "Abre Firefox, por favor" abrir_app firefox
blood run -- memoria corregir hecho_001 --campo valor --valor librewolf
blood run -- memoria borrar ep_002
blood run -- memoria exportar
blood run -- memoria ruta
```

#### Recuperación tipo RAG sin IA

```text
relevancia(frase, episodio) = coseno(vec(frase), vec(episodio))
                            × exp(-Δt / τ)
                            × importancia
```

- `τ` inicial ≈ 14 días; `importancia` inicial 1, sube con menciones (máx. 5).
- Se recuperan los 3–5 episodios con mayor relevancia por encima de un umbral.
- Ejemplos: «¿qué abrimos ayer?» → filtrar episodios de acción, rango de ayer,
  devolver la acción más reciente; «recuerdas lo de Blood» → búsqueda por
  coseno y resumen del episodio. Si no hay nada, **decir que no hay registro**.
- **Estado del prototipo:** `src/memoria.blood` mantiene la recuperación por
  coseno en RAM y `src/memoria_disco.blood` persiste y consulta el JSONL; la
  CLI conecta ambos al núcleo y al chat. El perfil vive en `profile.json` y la
  compactación explícita (`memoria compactar`, `conocimiento compactar`) ya
  existe; la poda determinista por antigüedad/baja importancia se ejecuta con
  `nerivia memoria podar --confirmar` y nunca en segundo plano. El conocimiento enseñado de hechos vive en
  `src/knowledge.blood` ([CONOCIMIENTO.md](CONOCIMIENTO.md)).
- **Olvido:** límite de episodios (p. ej. 5 000), poda de baja importancia y
  más de 180 días, y comando explícito «olvida lo que sabes de mí» (con
  confirmación `sí/no`) que borra perfil, episodios, conteos y pesos. En el
  prototipo actual el borrado es lógico y por id.

#### Futuro

- **SQLite como índice reconstruible** si el JSONL deja de bastar para
  velocidad; siempre se podrá borrar y reconstruir desde `memoria.jsonl`.
- Perfil (`profile.json`) con alias de apps ya existe ([PERFIL.md](PERFIL.md));
  faltan preferencias, sesiones y borrado total. El conocimiento enseñado
  (`knowledge.jsonl`) usa el mismo modelo de permisos; la corrección por append
  aún está pendiente.

### 7.7 Charla reflexiva (`src/reflection.blood`)

Estilo ELIZA en español, breve y no invasivo. Se activa cuando el router elige
`charla`:

- Reglas ordenadas por prioridad, con transformación de pronombres y personas
  (`yo→tú`, `me→te`, `mi→tu`, `mis→tus`, `estoy→estás`, `soy→eres`,
  `quiero→quieres`, `tengo→tienes`, `puedo→puedes`, `sé→sabes`, `voy→vas`).
- Ejemplos:

| Entrada | Reflejo posible |
|---|---|
| «Me siento cansado» | «¿Por qué dices que te sientes cansado?» / «¿Desde cuándo te sientes así?» |
| «Mi jefe no me escucha» | «Cuéntame más sobre tu jefe.» |
| «Quiero aprender Blood» | «¿Qué te atrae de aprender Blood?» |
| «No puedo concentrarme» | «¿Qué crees que te lo impide?» |
| «Me gusta la astronomía» | «¿Qué es lo que más te gusta de la astronomía?» |
| «¿Qué hora es?» | No es charla: se responde con la hora local si está permitido |
| «¿Eres humana o una IA?» | «Soy un programa con reglas y memoria, no una persona.» |

- Fallback: elegir la palabra más saliente (por frecuencia/rareza) y
  preguntar por ella con una plantilla, o usar una frase genérica de la
  gramática NLG («Entiendo. ¿Qué más piensas sobre eso?»).
- **Hechos**: si la frase es una pregunta factual que no está en la memoria ni
  en la configuración, responder «No lo sé; no tengo información sobre eso».
  No inventar.
- El usuario puede desactivar la charla (`[reflection] enabled = false`) o
  decir «no me psicoanalices» para volver al modo directo.

### 7.8 Decodificador de respuestas (`src/nlg.blood`, `src/style.blood`, `src/learner.blood`)

El NLG actual (`nlg.blood`) ya elige una alternativa ponderada con un RNG
determinista. Para aprender hacen falta tres cambios (propuestos):

1. **Candidatos con identidad**: además de `render`/`render_for`, exponer
   `render_candidates(symbol, situation, vars, k)` que devuelva
   `{id, text, base_weight}`. El `id` estable (p. ej. `abrir_ok/1`) permite
   guardar pesos y recompensas entre reinicios.
2. **Puntuación y muestreo**:

```text
score_i = base_i
        × peso_aprendido(situacion, i)
        × afinidad_estilo(texto_i, usuario)
        × (1 - penalizacion_repeticion si texto_i == ultima_respuesta)
P(i) = softmax(score_i / temperatura)
```

3. **Bandido contextual (exponential weights / Hedge)** por situación:

```text
tras recompensa r ∈ {+1, 0, -1}:
peso_i ← clamp(peso_i × 2^(η · r), w_min, w_max)     con η ≈ 0,25
w_min = 0,05, w_max = 8,0
exploración: mezclar con probabilidad ε ≈ 0,05 una elección uniforme
```

- Situaciones iniciales: `saludo`, `abrir_ok`, `abrir_error`,
  `abrir_opencode_ok`, `abrir_opencode_error`, `baja_confianza`,
  `app_desconocida`, `alias_aprendido`, `no_entiendo`, `memoria_nada`,
  `charla`, `generico`. El fallback ya implementado (`situacion → prefijo →
  generico`) sigue aplicando.
- **Estilo** (`style.blood`): modelo de bigramas/trigramas de las frases del
  usuario y de las respuestas aceptadas; no genera párrafos, solo puntúa
  candidatos (preferencia de respuestas cortas/largas, muletillas, palabras
  que usa). Se puede empezar con una señal simple de longitud preferida.
- **Cómo se infiere la recompensa** (se observa el turno siguiente, sin
  preguntar):
  - `+1`: «gracias», «perfecto», «vale», «sí», continúa la tarea, o la acción
    termina sin corrección;
  - `−1`: repite la misma orden, dice «no», «no era», «eso no», corrige,
    cancela o se queja;
  - `0`: sin señal clara, timeout o cambio de tema.
- La primera respuesta tras una acción es provisional; se confirma o corrige
  con el turno siguiente. Si no hay turno siguiente, queda `null` y no se
  actualiza.

### 7.9 Aprendizaje: bucle de refuerzo

```mermaid
flowchart LR
    RES["Respuesta mostrada<br/>id de variante"] --> OBS["Observar turno siguiente"]
    OBS --> RW{"¿Reacción?"}
    RW -->|"+1: gracias, sigue, tarea ok"| UP["Subir peso"]
    RW -->|"−1: repite, corrige, no"| DN["Bajar peso"]
    RW -->|"0: sin señal"| HOLD["Mantener"]
    UP --> W[("responses.json")]
    DN --> W
    HOLD --> W
    OBS --> EP[("episodes.jsonl")]
    OBS --> NB["Actualizar conteos Naive Bayes"]
    OBS --> AL[("alias en profile.json")]
    AL --> HOT["Actualizar hotwords / prompt STT"]
```

Reglas de aprendizaje:

- **Alias**: solo se guardan tras confirmación explícita del usuario; una
  corrección («no, era calculadora») actualiza el alias y los conteos.
- **NB**: una orden ejecutada con éxito (o confirmada) refuerza la clase y sus
  features; una corrección mueve el conteo a la clase correcta. Los conteos
  tienen límites por clase para que lo viejo pueda decaer.
- **Pesos de respuesta**: se actualizan por situación; nunca bajan de
  `w_min` (la variante no desaparece) ni superan `w_max`.
- **Estilo**: se actualiza con cada frase del usuario y con las respuestas que
  no fueron corregidas.
- **Vocabulario STT**: alias/palabras nuevas confirmadas se añaden a
  `hotwords` y al `initial_prompt` del helper en el siguiente arranque o al
  recargar configuración.
- **Sugerencias de hábitos** (opcional, apagado por defecto): si se repite la
  misma acción con la misma app en una franja horaria/día similar al menos
  4–5 veces en varias semanas, se ofrece «¿Quieres que abra Firefox?»; la
  asistente **no** ejecuta sola. Aceptar/rechazar también da recompensa.
- **Límites y transparencia**: todos los archivos son legibles y editables;
  «olvida lo que sabes de mí» lo borra todo; los logs muestran por qué se
  eligió una respuesta.

### 7.10 Máquina de estados del diálogo (`src/dialogue.blood`)

```mermaid
stateDiagram-v2
    state "Inactivo (esperando wake)" as Idle
    state "Procesando" as Process
    state "Ejecutando acción" as Exec
    state "Esperando confirmación" as Confirm
    state "Esperando aclaración / alias" as Clarify
    state "Esperando enseñanza" as Teach
    state "Esperando proyecto" as Project
    state "Charla reflexiva" as Chat
    state "Tarea OpenCode activa" as OpenCode

    [*] --> Idle
    Idle --> Process: wake + orden
    Process --> Confirm: confianza media o ambigua
    Process --> Clarify: app o intención desconocida
    Process --> Project: opencode sin proyecto
    Process --> Chat: no hay evidencia de orden
    Process --> Exec: orden con confianza alta
    Confirm --> Exec: sí
    Confirm --> Idle: no o timeout
    Clarify --> Exec: aclara app conocida
    Clarify --> Teach: usuario enseña algo nuevo
    Clarify --> Idle: no, no sé o timeout
    Teach --> Exec: lo aprendido permite actuar
    Teach --> Idle: guardado o descartado
    Project --> Exec: proyecto elegido
    Project --> Idle: no o timeout
    Exec --> OpenCode: tarea de código
    Exec --> Idle: acción terminada
    OpenCode --> Exec: nueva orden o continúa
    OpenCode --> Chat: charla
    OpenCode --> Idle: fin o timeout
    Chat --> Teach: no lo sé y ofrezco aprender
    Chat --> Process: nueva frase
    Chat --> Idle: basta o timeout
```

Estado (en memoria de trabajo): estado actual, pregunta pendiente, tipo de
enseñanza pendiente (alias, orden, hecho), opciones (candidatos de
intención/app), última orden, última respuesta y variante elegida, última app,
proyecto y sesión de OpenCode activos, timestamp del último turno. El timeout
de inactividad vuelve a `Idle`.

### 7.11 Honestidad

- Si se pregunta directamente si es humana, una IA o un robot, responde que es
  un programa local con reglas, probabilidades y memoria.
- No inventa datos, citas ni recuerdos. Si la memoria no tiene nada, lo dice.
- El encanto tipo ELIZA está en escuchar y reflejar, no en mentir.

### 7.12 «No sé» y aprendizaje por enseñanza

Requisito explícito del usuario: **Nerivia debe decir cuando no sabe algo; así lo
aprende.** El «no lo sé» no es un fallo: es el comienzo de una clase corta.
Regla de oro: nunca inventar. Si no hay conocimiento, se dice con claridad y se
ofrece aprender; si el usuario no quiere enseñar, no pasa nada.

| Situación | Qué dice Nerivia | Qué pregunta | Qué aprende |
|---|---|---|---|
| App/alias desconocido | «No conozco "el visual".» | «¿Qué aplicación es?» | alias → app_id |
| Orden desconocida | «No sé hacer eso todavía.» | «¿Qué debería hacer?» | ejemplo de frase → intención/acción existente (si es segura) |
| Dato factual desconocido | «No lo sé.» | «¿Me lo enseñas?» | hecho enseñado (pregunta → respuesta) |
| Recuerdo inexistente | «No tengo registro de eso.» | «¿Quieres contármelo?» | episodio si el usuario lo cuenta |
| Proyecto/sesión sin contexto | «No sé en qué proyecto.» | «¿En cuál quieres que trabaje?» | proyecto/sesión activa |

Flujo de enseñanza (estado `Esperando enseñanza` / `Teach`):

1. El router o la memoria detecta que no hay conocimiento suficiente.
2. Nerivia lo dice explícitamente y hace **una** pregunta concreta.
3. Se guarda la pregunta pendiente y el tipo de enseñanza; si el usuario dice
   «no sé», «da igual» o hay timeout, se descarta sin insistir.
4. La respuesta del usuario se interpreta según el tipo:
   - alias: nombre de app → se resuelve contra las apps conocidas; si es
     ambiguo, se pide confirmación;
   - orden: «es abrir la calculadora» → solo se acepta si mapea a una acción
     existente de la lista segura; nunca a shell libre;
   - hecho: «París» o «La capital de Francia es París» → se guarda como
     respuesta a la pregunta pendiente.
5. Nerivia confirma antes de guardar si hay duda: «¿Entendí bien que …?». Si es
   claro, guarda y responde «Vale, lo recordaré: …».
6. En la siguiente ocasión, el conocimiento enseñado se consulta antes de
   decir «no lo sé»; al usarlo puede atribuirlo: «Según me enseñaste, …».
7. Correcciones: «no es eso, es X» actualiza el hecho/alias; «olvídalo» borra
   esa entrada; «olvida lo que sabes de mí» borra todo.

Ejemplo de hecho:

```text
Usuario: Nerivia, ¿cuál es la capital de Francia?
Nerivia:    No lo sé. ¿Me lo enseñas?
Usuario: París.
Nerivia:    Vale, lo recordaré: la capital de Francia es París.
... más tarde ...
Usuario: Nerivia, ¿cuál es la capital de Francia?
Nerivia:    Según me enseñaste, París.
```

Ejemplo de app:

```text
Usuario: Nerivia, abre el visual.
Nerivia:    No conozco «el visual». ¿Qué aplicación es?
Usuario: Visual Studio Code.
Nerivia:    Vale, lo recordaré. Abriendo Visual Studio Code.
```

Ejemplo de límite seguro:

```text
Usuario: Nerivia, borra todos mis archivos.
Nerivia:    No sé hacer eso y no puedo ejecutar órdenes arbitrarias.
         Solo puedo abrir aplicaciones y pedir código a OpenCode.
```

Almacenamiento (`knowledge.jsonl`, una línea por conocimiento):

```json
{"id":"k1","kind":"hecho","question":"¿Cuál es la capital de Francia?","question_norm":"cual es la capital de francia","answer":"París","source":"usuario","ts":"2026-12-30T22:30:00Z","uses":0,"confirmations":1}
```

- `kind`: `hecho` (pregunta → respuesta), `orden` (frase de ejemplo →
  intención/acción), `alias` (se guarda en `profile.json`, no aquí).
- Búsqueda: normalización exacta y, si no, similitud coseno del vector hash de
  la pregunta; umbral alto (p. ej. 0,82). Si hay varias respuestas cercanas y
  distintas, Nerivia pregunta cuál; si ninguna supera el umbral, vuelve a decir
  «No lo sé» y ofrece enseñar. Los hechos enseñados son del usuario: se
  etiquetan como tales, no como verdad verificada.
- Lo enseñado no se inventa ni se generaliza solo: una respuesta sirve para
  preguntas muy parecidas; si el usuario quiere ampliar, que lo enseñe.
- Privacidad: `knowledge.jsonl` es local, legible y borrable; se incluye en
  «olvida lo que sabes de mí».
- Aprender de la reacción: si el usuario corrige una respuesta enseñada, se
  actualiza la entrada y se baja el peso de la variante de respuesta usada; si
  la confirma («eso es», «exacto»), se refuerza.

---

## 8. Módulos Blood

Estado y responsabilidades. Las firmas son orientativas: Blood está en
pre-alpha y se ajustan al compilador 0.0.27.

| Módulo | Estado | Responsabilidad | Funciones clave (orientativas) |
|---|---|---|---|
| `src/intents.blood` | Hecho | Plantillas, normalización, slots, match exacto | `normalize`, `Engine.add_list`, `add_rule`, `add_intent`, `match_text` |
| `src/nlg.blood` | Hecho | Gramática ponderada y `render_for` | `Grammar.add`, `render`, `render_for` |
| `src/text.blood` | Propuesto | Normalización/tokenización compartida y RNG | `normalize`, `tokens`, `features`; mover normalize aquí y reexportar |
| `src/features.blood` | Propuesto | FNV-1a, vector hash 256, coseno, similitud | `fnv1a`, `embed`, `cosine`, `similarity` |
| `src/classifier.blood` | Propuesto | Naive Bayes online, softmax, combinar plantilla | `train_seed`, `predict`, `update`, `combine` |
| `src/router.blood` | Propuesto | Mezcla de especialistas | `route(features) -> Probabilidades`, `learn(features, experto, r)` |
| `src/memory.blood` | Propuesto | Episodios, perfil, alias, sesiones, persistencia y olvido | `remember`, `retrieve`, `learn_alias`, `forget`, `save/load` |
| `src/knowledge.blood` | Prototipo | Conocimiento enseñado de hechos (`knowledge.jsonl`), búsqueda exacta y por coseno; flujo «no sé → enseñar» en el chat. Faltan alias, órdenes, corrección y olvido | `Store.ensure`, `Store.teach`, `lookup`, `Store.find` |
| `src/reflection.blood` | Propuesto | Reglas ELIZA, pronombres, fallback, preguntas honestas | `respond(text) -> Option<str>` |
| `src/style.blood` | Propuesto | N-gramas del usuario y puntuación de estilo | `observe`, `score(text)`, `prefer_length` |
| `src/learner.blood` | Propuesto | Pesos por situación, recompensa, muestreo | `choose(candidates, situation)`, `reward(id, r)` |
| `src/dialogue.blood` | Propuesto | Máquina de estados (incluye `Esperando enseñanza`) y orquestación del turno | `handle_turn(text, stt_conf) -> Respuesta`, `observe_reward` |
| `src/actions.blood` | Propuesto | Plan de acción, lanzar apps, OpenCode, sesiones | `execute(plan) -> Resultado` |
| `src/config.blood` | Propuesto | Cargar `config.toml` (posible `pkg/toml`) y validar | `load(path) -> Config` |
| `main.blood` | Hecho (mínimo) | CLI: parse/say; luego run/daemon/memory | `main` |

Notas de implementación:

- `src/intents.blood` ya compila y tiene 7 tests; `src/nlg.blood`, 6 tests. El
  total actual es 13. Mantener los tests existentes al mover código.
- La normalización actual vive en `intents.blood`; al crear `text.blood`,
  moverla allí y dejar en `intents` un alias o llamada para no romper firmas.
- El parser `intents` gana la primera intención que coincida; el orden de
  registro importa: `abrir_opencode` (con cola `{*:prompt}`) va antes que
  `abrir_app`, y `abrir_app` antes que un futuro `abrir_app_desconocida`.
- Para aprender respuestas hay que exponer las alternativas con `id` desde
  `nlg.blood`; `render_for` se conserva para CLI/tests y como fallback.
- `main.blood` ya usa `std.sys.Stdio`, `std.sys.Env`; el daemon necesitará
  además procesos, archivos y tiempo (verificar APIs en Blood 0.0.27 con
  `blood guide`).

---

## 9. Helper de voz y protocolo JSONL

### 9.1 Responsabilidades del helper (`tools/nerivia_voice.py`)

- Capturar con `pw-record` y reproducir con `pw-play`.
- Cargar Vosk (wake), faster-whisper (dictado) y Piper (TTS).
- Detectar wake, grabar la orden, medir silencio/duración y transcribir.
- Sintetizar y reproducir respuestas.
- Aplicar filtros de audio y de alucinaciones.
- Emitir eventos y aceptar órdenes por JSONL (una línea = un JSON).
- **No** clasificar intenciones ni decidir acciones.

Se ejecuta con `~/.local/share/nerivia/venv/bin/python tools/nerivia_voice.py`.
Los modelos se localizan bajo `~/.local/share/nerivia/models/` (o `NERIVIA_DATA`).

### 9.2 Protocolo JSONL (propuesto)

Helper → Blood:

```json
{"type":"ready","models":{"wake":"vosk-small-es","stt":"base","tts":"es_ES-davefx-medium"}}
{"type":"wake","phrase":"oye neri","confidence":0.93,"t":1767132600}
{"type":"speech_start","t":1767132601}
{"type":"speech_end","reason":"silence","duration_ms":1800}
{"type":"transcript","text":"abre firefox","confidence":0.91,"duration_ms":2300,"stt_ms":2410}
{"type":"speak_done","id":"r1","ms":1200}
{"type":"error","code":"mic","message":"no se pudo abrir pw-record"}
```

Blood → Helper:

```json
{"type":"configure","wake_phrases":["oye neri","hola neri","hey neri"],"stt_model":"base","hotwords":["Nerivia","Firefox","OpenCode","Blood"],"voice":"es_ES-davefx-medium","silence_ms":700}
{"type":"speak","id":"r1","text":"Vale, abriendo Firefox."}
{"type":"listen","mode":"command"}
{"type":"stop"}
```

Reglas:

- Las respuestas a `speak` se correlacionan por `id`; el helper no escucha
  mientras habla.
- Si el helper muere, el daemon lo reinicia con backoff y vuelve a `Idle`.
- Todo es local; no hay sockets de red en la v1. Si más adelante se separa en
  servicios, se puede seguir el estilo de Wyoming (JSONL + PCM).
- Para depurar sin micro: `tools/nerivia_voice.py --wav archivo.wav --once`
  (propuesto) transcribe un WAV y lo imprime, sin Vosk ni `pw-record`.

### 9.3 Ajustes de audio/STT/TTS

| Parámetro | Valor inicial | Nota |
|---|---|---|
| Frecuencia | 16 000 Hz mono s16 | Requisito de Vosk/Whisper |
| Silencio fin de orden | 700 ms | Calibrar con voz real y ruido |
| Duración máxima de orden | 8000 ms | Evitar grabaciones infinitas |
| Umbral RMS mínimo | calibrar | Descartar silencio; evitar alucinaciones |
| Modelo STT | `base`, `int8`, 4 hilos | `tiny` opcional; `small` descartado |
| Prompt STT | español + apps + nombre | Actualizar con alias aprendidos |
| Voz TTS | `es_ES-davefx-medium` | Alternativa `es_ES-sharvard-medium` |
| Wake | frases de 2 palabras | Coincidencia exacta de frase completa |

---

## 10. Acciones y seguridad

### 10.1 Abrir aplicaciones

- Lista de apps en configuración (`config.toml`), con alias, nombre visible y
  lanzador.
- Lanzar **sin shell**: ejecución directa del binario configurado
  (`exec = "firefox"`) o apertura de la entrada `.desktop` por ID
  (`desktop = "firefox.desktop"`). Verificar en PikaOS el método disponible
  (`gio launch`, `gtk-launch`, `xdg-open`); nunca construir una línea de
  comandos con el texto dictado.
- Aliases iniciales de ejemplo: Firefox (`firefox`, `navegador`), OpenCode,
  calculadora, terminal.
- Si el alias no existe o es ambiguo: confirmar/aclarar antes de lanzar.

### 10.2 OpenCode

- Proyectos configurados en `[projects.<id>]` con `path` y `aliases`.
- Primera tarea: `opencode run --format json "<prompt>"` con `cwd` = proyecto
  (sin `--session`).
- Tareas siguientes: `opencode run --format json --session <id> "<prompt>"`.
- «Continúa» / «sigue»: reutiliza el último proyecto/sesión activos; si no hay,
  pregunta cuál.
- Del JSON de salida se guarda el `session_id` y se extrae un resumen corto
  para hablar; nunca leer bloques largos de código en voz alta.
- **Permisos**: por defecto no se pasa `--auto` ni banderas que automaticen
  aprobaciones. Validar en fase 2 el comportamiento real de `opencode run` ante
  permisos y mostrar confirmación si hace falta.
- **Confirmación**: obligatoria si la confianza de STT es baja, si el prompt es
  demasiado corto o si el proyecto es ambiguo.
- Timeout configurable y cancelación; el proceso OpenCode es independiente del
  daemon (si falla, Nerivia sigue viva).

### 10.3 Política de seguridad

- Nada de ejecutar comandos de shell dictados por voz.
- Las acciones disponibles son una lista cerrada: abrir app, ejecutar tarea de
  OpenCode en proyecto permitido, continuar sesión, recordar/olvidar,
  hablar.
- Las acciones destructivas (olvidar memoria, cancelar tarea) piden
  confirmación `sí/no`.
- Los logs no guardan audio por defecto, solo texto y metadatos; el WAV
  temporal se borra tras transcribir (o se guarda solo con `--debug-audio`).
- Los archivos de memoria son del usuario y se pueden borrar a mano en
  cualquier momento.

---

## 11. Configuración y datos

### 11.1 Esquema orientativo de `~/.config/nerivia/config.toml`

```toml
[assistant]
name = "Nerivia"                 # nombre definitivo
wake_phrases = ["oye neri", "hola neri", "hey neri"]
language = "es"
voice = "es_ES-davefx-medium"
honest_about_being_ai = true

[audio]
sample_rate = 16000
channels = 1
format = "s16"
silence_ms = 700
max_command_ms = 8000

[stt]
model = "base"
compute_type = "int8"
cpu_threads = 4
initial_prompt = "El usuario habla con Nerivia, una asistente para Linux. Aplicaciones: Firefox, OpenCode. Órdenes: abre Firefox, abre OpenCode y escribe código en Blood."
hotwords = ["Nerivia", "Firefox", "OpenCode", "Blood"]
min_confidence = 0.75        # provisional, calibrar

[tts]
engine = "piper"
voice_model = "~/.local/share/nerivia/models/piper/es_ES-davefx-medium.onnx"
play_command = "pw-play"

[opencode]
executable = "opencode"
default_project = "nerivia"
confirm_low_confidence = true
auto_approve = false

[projects.nerivia]
path = "~/nerivia"
aliases = ["nerivia", "el proyecto nerivia"]

[apps.firefox]
aliases = ["firefox", "navegador"]
desktop = "firefox.desktop"
# exec = "firefox"            # alternativa sin shell

[apps.calculadora]
aliases = ["calculadora"]
exec = "qalculate-gtk"        # ajustar al binario real del sistema

[apps.terminal]
aliases = ["terminal", "consola"]
exec = "xterm"                # ajustar

[memory]
dir = "~/.local/share/nerivia"
episodes_max = 5000
recency_days = 14
suggest_habits = false

[knowledge]
teach_unknown = true          # decir «no sé» y ofrecer aprender
min_similarity = 0.82
attribute_answers = true      # «Según me enseñaste, …»

[learning]
exploration = 0.05
learning_rate = 0.25
min_weight = 0.05
max_weight = 8.0

[reflection]
enabled = true

[gestures]                    # experimento opcional; apagado por defecto (§6.5)
enabled = false
mode = "claps"                # "claps" (sin cámara) o "claps_gesture"
claps = 2
clap_window_ms = 1000
camera_timeout_ms = 3000
gesture = "open_palm"         # "open_palm" o "t"; decidir con mediciones
save_images = false           # siempre false
```

### 11.2 Datos en disco

```text
~/.config/nerivia/config.toml        configuración editable
~/.local/share/nerivia/
  venv/                           Python 3.12 + dependencias
  models/
    vosk-model-small-es-0.42/
    whisper/models--Systran--faster-whisper-{tiny,base,small}/
    piper/es_ES-davefx-medium.onnx
    piper/es_ES-sharvard-medium.onnx
  profile.json                    alias, preferencias, sesiones OpenCode
  episodes.jsonl                  memoria episódica (una línea por episodio)
  knowledge.jsonl                 hechos y órdenes enseñados por el usuario
  classifier.json                 conteos Naive Bayes y pesos del router
  responses.json                  pesos aprendidos por situación y variante
  style.json                      n-gramas/estadísticas de estilo
  voice-recordings/               WAV de calibración con voz real (local, borrable; no se versiona)
  experiments/gestures.jsonl      métricas numéricas del experimento gestual (sin imágenes)
  logs/nerivia.log                   log rotativo (texto, sin audio por defecto)
```

`$XDG_RUNTIME_DIR/nerivia/` (o `/tmp/opencode` en pruebas) se usa para WAV
temporales, que se borran tras cada reproducción.

### 11.3 Ejemplos de datos

`episodes.jsonl`:

```json
{"ts":"2026-12-30T22:10:00Z","kind":"action","user_text":"abre firefox","intent":"abrir_app","slots":{"app":"firefox"},"action":"open_app:firefox","result":"ok","response_id":"abrir_ok/1","reward":null}
```

`profile.json`:

```json
{
  "schema": 1,
  "aliases": {
    "visual": {"app": "vscode", "display": "Visual Studio Code", "confirmed": 2, "learned_at": "2026-12-30T22:15:00Z"}
  },
  "preferences": {"tone": "cercano", "verbosity": "corta"},
  "sessions": {
    "nerivia": {"session_id": "ses_xxx", "updated_at": "2026-12-30T22:20:00Z"}
  }
}
```

`knowledge.jsonl`:

```json
{"id":"k1","kind":"hecho","question":"¿Cuál es la capital de Francia?","question_norm":"cual es la capital de francia","answer":"París","source":"usuario","ts":"2026-12-30T22:30:00Z","uses":0,"confirmations":1}
```

`responses.json` (esquema):

```json
{
  "abrir_ok": [
    {"id": "abrir_ok/0", "weight": 1.4},
    {"id": "abrir_ok/1", "weight": 0.8}
  ]
}
```

---

## 12. Progresión de aprendizaje

Cómo se nota que mejora con el uso, sin entrenar un modelo:

| Etapa | Cuándo | Qué aprende | Señal observable |
|---|---|---|---|
| 0. Semilla | Día 1 | Plantillas, NLG, respuestas variadas; nada de memoria | Entiende las órdenes del catálogo; si no sabe, lo dice y pregunta |
| 1. Observa | Primeras sesiones | Episodios, conteos NB, alias y hechos enseñados tras confirmación | «No conozco X» / «No lo sé» → aprende «X = App» o el dato y lo usa la próxima vez |
| 2. Adapta | ~Semana 1 | Pesos de respuesta por situación, estilo (longitud/tono), vocabulario STT | Deja de usar respuestas que corriges; usa el tono que te funciona; reconoce mejor tus nombres |
| 3. Recuerda y refleja | Semanas 2–3 | Recuperación por coseno+recencia; conocimiento enseñado; reflejos con palabras tuyas | «¿Qué abriste ayer?» responde con el episodio real; un dato enseñado se recuerda y se atribuye; charla más coherente |
| 4. Sugiere | Mes 1 (opcional) | Patrones de hábitos repetidos | Ofrece «¿Quieres que abra Firefox?» sin ejecutar sola; aprende de tu sí/no |

### 12.1 Ejemplo de un día con la etapa 2

1. «Oye Neri, abre el visual» → no conoce «visual»; pregunta «¿Qué
   aplicación es?».
2. «Visual Studio Code» → confirma, guarda alias y abre.
3. «Oye Neri, abre el visual» → abre directo y responde «Vale, abriendo
   Visual Studio Code».
4. «No, hoy quiero el navegador» → recompensa negativa para la respuesta
   anterior y corrección si hizo falta.
5. «Oye Neri, ¿cuál es la capital de Francia?» → no lo sabe; dice «No lo sé.
   ¿Me lo enseñas?» → «París» → «Vale, lo recordaré». La próxima vez responde
   «Según me enseñaste, París».
6. «Oye Neri, ¿qué abrimos ayer?» → memoria recupera el episodio y responde
   sin inventar.

### 12.2 Qué se guarda y qué no

- Se guarda: alias confirmados, hechos y órdenes enseñados, conteos de
  palabras por intención, pesos de respuestas, estadísticas de estilo,
  episodios de acciones/charla relevantes, sesiones de OpenCode, preferencias.
- No se guarda: audio crudo por defecto, ubicación, contactos, contenido de
  archivos ajenos al proyecto, credenciales.
- El usuario puede inspeccionar, editar o borrar todo.

### 12.3 Criterios de aceptación del aprendizaje

- Tras 5 refuerzos positivos, la variante A de una situación se elige >70 %
  de las veces (con exploración del 5 %).
- Tras 3 correcciones negativas, su probabilidad baja respecto al valor
  inicial.
- Un alias enseñado una vez se reconoce en la siguiente orden.
- Ante una app, orden o dato desconocido, Nerivia lo dice explícitamente y
  pregunta; no inventa ni ejecuta shell.
- Tras enseñarle un hecho, lo recuerda en la siguiente pregunta y lo atribuye
  («Según me enseñaste…»); si el usuario dice «no sé» cuando Nerivia pregunta, se
  descarta la enseñanza sin insistir.
- Una orden enseñada solo se acepta si mapea a una acción segura existente.
- Tras una corrección de intención, la misma frase (o parecida) se clasifica
  correctamente.
- «Olvida lo que sabes de mí» deja los datos de aprendizaje en el estado
  semilla.
- Nada de lo anterior requiere red ni GPU y el turno de texto tarda <10 ms.

---

## 13. NLG e intents: lo que ya existe

### 13.1 Plantillas de intención (`src/intents.blood`)

Sintaxis (subconjunto de HassIL reescrito en Blood):

```text
(abre|abrir|lanza) [el|la] {apps:app}
[oye] [nerivia] <abrir> opencode [y] (escribe|haz|crea) [que] {*:prompt}
```

- `(a|b)`: alternativas; `[a|b]`: opcional; `{lista:slot}`: valores de una
  lista; `<regla>`: plantilla reutilizable; `{*:slot}`: comodín final que
  captura el resto del texto original.
- Normalización: minúsculas, sin acentos ni signos.
- `Engine.match_text` exige coincidencia de la frase completa y devuelve la
  primera intención que coincide.
- Intenciones de ejemplo actuales: `abrir_opencode`, `abrir_app`, `continuar`.
- Tests actuales: normalización, app con artículo opcional, prompt crudo,
  «abre opencode» a secas, continuar, orden desconocida.

### 13.2 Gramática de respuestas (`src/nlg.blood`)

```blood
let g = nerivia.nlg.Grammar.new()
g.add("abrir", "#open# #app#.", 1)
g.add("open", "Vale, abriendo", 3)
g.add("open", "Hecho, abro", 2)
g.add("open", "Listo, abriendo", 1)
g.add("generico", "Hecho.", 1)
let frase = g.render_for("abrir_ok", vars, 7)   // "Hecho, abro Firefox."
```

- Alternativas ponderadas; símbolos `#nombre#` anidados; variables desde un
  `Map<str, str>`; RNG determinista con semilla.
- `render_for` busca `situacion`, si no existe el prefijo antes de `_`, y si no
  `generico`.
- Test existente: la frase termina en «Firefox.».

### 13.3 Comandos actuales

```sh
cd ~/nerivia
export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"
blood run -- parse "Oye Neri, abre la calculadora"
# intent: abrir_app
# slot app: calculadora

blood run -- parse "Abre OpenCode y escribe una función en Blood que sume dos números"
# intent: abrir_opencode
# slot prompt: una función en Blood que sume dos números

blood run -- say abrir_ok Firefox
# Hecho, abro Firefox.

blood check && blood test && blood lint
```

---

## 14. Ecosistema open source y licencias

Detalle completo en `docs/OSS.md`. Resumen:

| Proyecto | Licencia | Uso en Nerivia | Estado |
|---|---|---|---|
| [Tracery](https://github.com/galaxykate/tracery) | Apache-2.0 | Idea de gramática `#simbolo#`; reimplementada con pesos, variables y situaciones en `src/nlg.blood` | Adaptado |
| [HassIL](https://github.com/home-assistant/hassil) | Apache-2.0 | Sintaxis de plantillas de frase; subconjunto reimplementado en `src/intents.blood` | Adaptado |
| [Vosk](https://github.com/alphacep/vosk-api) | Apache-2.0 | Wake: spotter con gramática de dos palabras + verificación posterior | Adoptado (helper) |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | Dictado `base` en CPU | Adoptado (helper) |
| [Piper (piper1-gpl)](https://github.com/OHF-Voice/piper1-gpl) | GPL-3.0-or-later | TTS como proceso externo | Adoptado (helper) |
| [OpenCode](https://github.com/anomalyco/opencode) | MIT | Tareas de código vía `opencode run` | Ya instalado v2.7.0 |
| [Mumbles](https://github.com/Vyeche/Mumbles) | MIT | Patrones: `pw-record`, RMS/silencio, filtro de alucinaciones, hilos de CPU | A adaptar en fase 3 |
| [blood-vad](https://github.com/y0u-0/blood-vad) | MIT | VAD Silero en Blood para endpointing | Candidato fase 2/3 |
| [openWakeWord](https://github.com/dscripka/openWakeWord) | Apache-2.0 | Modelo de wake entrenable para «Nerivia» | Futuro (fase 4+) |
| [Wyoming](https://github.com/OHF-Voice/wyoming) | MIT | Inspiración para IPC JSONL + PCM | Referencia |
| [Leon](https://github.com/leon-ai/leon) | MIT | Organización de skills/intenciones | Referencia |
| [OpenVoiceOS](https://github.com/OpenVoiceOS/ovos-core) | Apache-2.0 | Ideas de pipeline; demasiado pesado | Solo referencia |

Criterio de licencias: el núcleo de Nerivia es MIT; Piper es GPL-3.0 y se usa
como programa separado (no se enlaza, no se copia su código); las ideas de
Tracery/HassIL se reescribieron y se atribuyen en `THIRD_PARTY_NOTICES.md`.
Los modelos descargados tienen sus propias licencias; no se meten en el repo.
La publicación en GitHub se hizo el 1-1-2027; estas atribuciones ya están
incluidas en el repositorio.

---

## 15. Instalación y operación

### 15.1 Rutas

| Qué | Dónde |
|---|---|
| Repo | `~/nerivia` |
| Blood | `~/.blood/bin/blood` |
| uv | `~/.local/bin/uv` |
| Python + dependencias | `~/.local/share/nerivia/venv` (Python 3.12.16) |
| Modelos | `~/.local/share/nerivia/models/` |
| Config | `~/.config/nerivia/config.toml` |
| Datos/aprendizaje | `~/.local/share/nerivia/` (JSON/JSONL) |
| PATH | `~/.bashrc`: `export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"` |

### 15.2 Instalación reproducible

```sh
cd ~/nerivia
./scripts/setup-tools.sh
```

El script no usa `sudo`: instala Blood, uv, Python 3.12, dependencias fijadas
en `tools/requirements.txt`, voces Piper, Vosk es pequeño y Whisper `tiny` +
`base`. Es idempotente. (Se corrigió la ruta de descompresión de Vosk para que
quede en `models/`). El 30-12-2026 se pasó de Eris a Nara. El 31-12-2026 se
renombró Nara a Nerivia: el repo pasó a `~/nerivia`, los modelos y el venv a
`~/.local/share/nerivia/` (se dejaron enlaces `~/nara` y
`~/.local/share/nara` para no romper rutas antiguas del venv) y las variables
de entorno pasaron a `NERIVIA_DATA`, `NERIVIA_VOICE` y
`NERIVIA_VOICE_HELPER`.

### 15.3 Ejecución y servicio (prototipo)

- `nerivia run` en una terminal para probar el bucle de voz.
- `scripts/install-service.sh` escribe la unidad de usuario systemd
  (`~/.config/systemd/user/nerivia.service`) que ejecuta `blood run -- run` con
  `Restart=on-failure` y logs en journald (`journalctl --user -u nerivia.service`);
  soporta `--now` y `--uninstall`; no requiere root. Ver [SERVICIO.md](SERVICIO.md).
- El arranque automático con voz real sigue condicionado a validar el micrófono.

---

## 16. Plan de fases

| Fase | Nombre | Entregables | Criterio de salida | Estado |
|---|---|---|---|---|
| 0 | Base | Análisis PC, herramientas, `intents`, `nlg`, docs, renombrado a Nerivia | `blood check/test/lint` OK; 13 tests | **Completada** |
| 1 | Núcleo probabilístico | `text`, `features`, `classifier`, `router`, semilla NB, tests | Clasificación con umbrales y router pasan batería de frases; <10 ms | Propuesta |
| 2 | Memoria, conocimiento y conversación | `memory`, `knowledge`, `reflection`, `dialogue`, `learner`, `style`, persistencia JSON, flujo «no sé → enseñar», olvido | Alias y hechos aprendidos, «no sé» honesto, recuerdo real, recompensas cambian pesos, «olvida» funciona | Propuesta |
| 3 | Voz y acciones | Helper Python, protocolo JSONL, wake en dos etapas, `actions`, lanzador apps, `opencode run`, `nerivia run` | Prueba real: «oye Neri, abre Firefox» y «oye Neri, abre OpenCode y escribe …», con voz real | Propuesta |
| 4 | Producto | `config.toml`, CLI `memory`, servicio systemd, logs, afinado con voz real | Uso diario estable; arranque automático; sin regresiones | Propuesta |
| 5 | Publicación open source | CI (`blood check/test/lint`), ejemplos, release v0.1, entrada en `awesome-blood` | CI verde, release v0.1 y entrada en `awesome-blood` | En parte: repo público con licencia, atribuciones, temas y README con portada; faltan CI y release |

Orden recomendado dentro de la fase 1: `text` + `features` → tests → `classifier`
→ tests → `router` → integrar con `main.blood` (`nerivia parse --probs` o
similar).

**Experimentos opcionales (fuera de las fases, en ramas aparte):**

- **Voz real:** `tools/record_voice.py` graba 20 llamadas y 20 frases
  parecidas en silencio y con música para comparar gramáticas y umbrales con
  los mismos WAV (§17.3). El audio sintético ya no basta para calibrar.
- **Modo gestual:** dos aplausos sin cámara y, si hace falta, comparación
  palma abierta vs «T» con aciertos, falsas activaciones, latencia y CPU
  (§6.5, §17.5). Apagado por defecto y sin guardar imágenes.

---

## 17. Pruebas y métricas

### 17.1 Pruebas automáticas (Blood)

- `intents`: las 7 actuales + frases con «Nerivia» + app desconocida.
- `nlg`: las 6 actuales + `candidates` con ids + pesos por situación.
- `features`: vector determinista, coseno de frases parecidas > no parecidas,
  invariancia a acentos.
- `classifier`: acierta frases semilla; tras corrección cambia la predicción;
  probabilidades suman ~1.
- `learner`: tras 5 recompensas + la variante sube y se elige >70 %; tras 3
  negativas baja; respeta `w_min`/`w_max`.
- `memory`: guardar/recuperar episodio, recencia baja el score, «olvida» deja
  todo vacío, alias aprendido se recupera.
- `knowledge`: pregunta desconocida → «no lo sé» + ofrecer enseñar; tras
  enseñar un hecho, la misma pregunta (o casi) devuelve la respuesta y se
  atribuye; corregir y olvidar funcionan; una orden enseñada fuera de la lista
  segura se rechaza.
- `reflection`: 20 frases de ejemplo producen reflejos gramaticales; «¿eres
  humana?» responde con la verdad; pregunta factual desconocida → «no lo sé» y
  ofrece aprender.
- `dialogue`: confirmación `sí` ejecuta, `no` cancela, timeout vuelve a Idle;
  «continúa» reutiliza la sesión; «no sé» descarta la enseñanza pendiente sin
  insistir; tras enseñar un alias se ejecuta la acción la próxima vez.

### 17.2 Pruebas del helper (Python)

- `--wav archivo.wav --once` con audios de Piper y con grabaciones reales.
- Wake en dos etapas: Vosk propone candidato y la verificación (Whisper
  `tiny`/`base`) confirma que la frase de wake está completa; probar
  verdaderos positivos con «oye Neri», «hola Neri», «hey Neri» y distractores
  como «Oye, abre el navegador», «Oye, nada», «Nerivia» suelto y «Eres muy
  listo».
- Grabación: silencio, ruido, voz baja, frases largas (corte a 8 s), micrófono
  ocupado, `pw-record` ausente.
- TTS: texto corto/largo, voz alternativa, error de Piper/`pw-play` no tumba el
  daemon.
- Protocolo: mensajes inválidos se ignoran con log; el helper no bloquea al
  núcleo.

### 17.3 Pruebas con voz real (fase 3–4)

Primero, grabar con `tools/record_voice.py` (local, 16 kHz mono, en
`~/.local/share/nerivia/voice-recordings/`):

- 20 llamadas de wake («Oye Neri», «Hola Neri», «Hey Neri»);
- 20 frases parecidas que no deben activar («Oye, nada», «Hola, clara»,
  «Oye, abre el navegador», «Nerivia» suelto, …);
- los mismos casos en silencio y con música.

Comparar con los mismos WAV: gramática de wake sola frente a gramática con
competidores y `[unk]`, y verificación con Whisper `tiny`/`base`. Medir
activaciones correctas, falsas activaciones por hora, WER percibido y latencia
por etapa.

- 20 órdenes de apps, 10 de OpenCode, 10 de memoria/charla, con y sin ruido.
- Ajustar `silence_ms`, umbral RMS, `min_confidence`, prompt/hotwords y frases
  de wake con datos reales, no con audio sintético.

### 17.5 Experimento gestual (rama aparte, sin imágenes)

- Pruebas unitarias de detección de dos aplausos con audio sintético (dos
  aplausos válidos, uno solo, separación excesiva, ruido continuo).
- Benchmarks de cámara: apertura, FPS, CPU y latencia de gesto.
- Sesiones guiadas con palma abierta vs «T» y una hora de música para contar
  falsas activaciones.
- Verificar que no se crea ningún archivo de imagen o vídeo.

### 17.4 Objetivos de calidad

| Métrica | Objetivo inicial |
|---|---|
| Latencia texto (Blood) | < 10 ms por turno |
| Latencia desde fin de orden a inicio de voz | ≤ 5,5 s con `base` |
| Wake | ≥ 95 % con voz real; falsos positivos < 1/hora en uso normal |
| Clasificación de órdenes semilla | 100 % exactas; paráfrasis ≥ 85 % |
| Ejecución de orden con STT baja confianza | 0 % sin confirmar |
| Respuestas que repiten la última | < 10 % sin penalización; 0 % forzado |
| Memoria | 0 recuerdos inventados; 100 % de «no lo sé» cuando no hay dato |
| Desconocimiento honesto | 100 % de casos no sabidos responden «no lo sé» / «no conozco»; 0 % inventa |
| Enseñanza | 100 % de alias y hechos enseñados se recuerdan en la siguiente consulta |
| Modo música (dos aplausos) | medir primero; falsas activaciones < 1/hora antes de considerarlo (objetivo provisional) |

---

## 18. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Falsos positivos de wake («oye …», «eres»…) | Se activa sola | Vosk solo como spotter + verificación con Whisper en dos etapas (§6.2); modelo openWakeWord propio; medir con voz real |
| STT falla con nombres o ruido | Orden equivocada | `initial_prompt` + `hotwords`; confirmación con baja confianza; alias aprendidos; `tiny`/`base` según caso |
| Micrófono interno con ruido | Alucinaciones, órdenes basura | Umbral RMS/VAD, filtro de alucinaciones, `condition_on_previous_text=False` |
| 2 núcleos / 6,7 GiB | Lentitud | CPU int8, 4 hilos, sin LLM; `small` descartado; debounce de wake |
| Wayland sin inyección de texto | No se puede dictar a la ventana de OpenCode | `opencode run` por CLI; sin dependencias de `wtype`/`ydotool` |
| `sudo` con contraseña | No instalar paquetes del sistema | Todo en el home; script sin `sudo` |
| OpenCode ejecuta cambios o permisos | Acción no deseada | Sin `--auto`; confirmación con baja confianza; proyectos en allowlist; timeout |
| Sobrecorrección del aprendizaje | Respuestas raras o sesgadas | Límites de pesos, exploración, decaimiento, fácil borrado |
| Parecer «creepy» o mentir | Pérdida de confianza | Charla breve y desactivable; honestidad al preguntar; decir «no sé»; memoria visible y borrable |
| Aprender un dato erróneo o malicioso | Respuesta incorrecta o riesgo | Lo enseñado se etiqueta como del usuario y se atribuye; se corrige/olvida fácil; órdenes nuevas solo si mapean a acciones seguras |
| Licencias (Piper GPL, modelos) | Problema al publicar | Piper como proceso separado; modelos fuera del repo; atribuciones en `THIRD_PARTY_NOTICES.md` |
| Nombre de repo ocupado | Fricción al publicar | Elegir nombre y comprobar GitHub antes de la fase 5 |
| Cámara y privacidad | Desconfianza; imágenes sensibles | Apagada por defecto; se abre solo tras dos aplausos; sin guardar imágenes; LED visible; interruptor |
| Dos aplausos en música o vídeo | Pausas molestas | Medir falsas activaciones por hora; si son altas, confirmar con gesto; restaurar si no hay orden |
| Gesto con poca luz o manos ocluidas | No detecta o falla | Comparar palma abierta vs «T»; confianza y varios fotogramas; timeout; nunca autoriza acciones sensibles |
| El documento se desactualiza | Una IA o persona asume cosas falsas | Protocolo §0; actualizar §3 y §16 en cada tarea |

---

## 19. Registro de decisiones

| ID | Decisión | Motivo | Estado |
|---|---|---|---|
| D1 | Núcleo en Blood | Objetivo del proyecto y aporte a la comunidad | Vigente |
| D2 | Herramientas de audio/STT/TTS como proceso Python aparte | Librerías maduras; el núcleo queda testeable sin micro | Vigente |
| D3 | `pw-record`/`pw-play` (PipeWire), no `parecord` | `parecord` falló en este equipo | Vigente |
| D4 | Vosk (gramática de 2 palabras) como spotter de wake + verificación con Whisper antes de despertar | Vosk solo da falsos positivos con «Oye, abre…»/«Oye, nada»; ver §6.2 | Vigente; calibrar con voz real |
| D5 | Whisper `base` por defecto, `tiny` opcional, `small` descartado | Mejor equilibrio precisión/tiempo en este CPU | Vigente; recalibrar con voz real |
| D6 | Piper como TTS externo; voces davefx/sharvard | Local, sin `ffmpeg`; GPL aislada | Vigente |
| D7 | Sin LLM ni red neuronal en el camino crítico | Hardware y objetivo del usuario | Vigente; el experimento gestual opcional (MediaPipe) queda fuera del camino crítico, apagado por defecto y sujeto a revisión si se adopta |
| D8 | Núcleo probabilístico con algoritmos clásicos | «Parecer IA sin serlo» de forma explicable | Propuesto (fase 1–2) |
| D9 | Charla reflexiva ELIZA + honestidad; decir «no sé» | Efecto ELIZA sin engañar; requisito del usuario | Propuesto |
| D10 | Memoria y pesos en JSON/JSONL legibles, con borrado | Privacidad, auditoría y facilidad de desarrollo | Propuesto |
| D11 | OpenCode con `opencode run --format json --session`, sin `--auto` por defecto | Reutilizar sesión y controlar permisos | Vigente; validar en fase 3 |
| D12 | Sin shell para lanzar apps; acciones en lista cerrada | Seguridad | Vigente |
| D13 | Herramientas y modelos fuera del repo (`~/.local/share/nerivia`) | `blood check` rechaza symlinks y escanea el árbol; repo ligero | Vigente |
| D14 | Licencia MIT para Nerivia; atribuciones separadas | Publicación open source en GitHub | Vigente |
| D15 | Nombre definitivo: **Nerivia** (renombrado desde Nara el 31-12-2026) | Elegido por el usuario; «Nara» se cambió por «Nerivia»; «Eris» se descartó por sonar como «eres» y por colisiones | Vigente |
| D16 | «No sé» explícito y aprendizaje por enseñanza | Requisito del usuario: decir cuando no sabe algo para que lo aprenda (hechos, alias, órdenes seguras) | Vigente; se implementa en fase 2 |
| D17 | GitHub público como `Vulpentag/nerivia-assistant` (1-1-2027); antes repo local sin publicar | Decisión del usuario; publicación el 1-1-2027 | Vigente |
| D18 | Modo música y modo gestual como experimento opcional, apagado por defecto y sin guardar imágenes | Idea del usuario; privacidad y bajo riesgo | Vigente (experimento) |
| D19 | Empezar por dos aplausos sin cámara; añadir gesto solo si hay demasiadas falsas activaciones; comparar palma abierta vs «T» | Menor complejidad y privacidad; propuesta de Claude | Vigente (experimento) |
| D20 | Grabar voz real (20 wake + 20 parecidas, silencio y música) antes de calibrar wake | El audio sintético ya no aporta; `tools/record_voice.py` | Vigente; pendiente de grabar |

---

## 20. Preguntas abiertas y próximos pasos

### 20.1 Decisiones que necesita el usuario

Resueltas: nombre **Nerivia** (D15), publicación en GitHub (D17) y decir «no sé»
para aprender (D16). Quedan:

1. **Charla reflexiva**: ¿activada por defecto cuando la frase no es una orden,
   o solo tras «charlemos»? Propuesta: por defecto si no hay evidencia de
   orden; nunca si hay orden dudosa (ahí se confirma).
2. **Honestidad**: ¿confirmas que responda que es un programa cuando se lo
   pregunten? Propuesta: sí, siempre.
3. **OpenCode**: ¿te vale `opencode run` sin `--auto` con confirmación en baja
   confianza, o prefieres otro modo de permisos?
4. **Idioma**: ¿solo español por ahora, o bilingüe español/inglés?
5. **Apps y proyectos iniciales**: lista real de apps (binarios/`.desktop`) y
   rutas de proyectos para `config.toml`.
6. **Voz Piper**: ¿davefx, sharvard u otra?
7. **Sugerencias de hábitos**: ¿apagadas por defecto (propuesta) o encendidas
   cuando haya datos?
8. **Modo gestual**: ¿lo dejamos como experimento activable manualmente,
   apagado por defecto? Propuesta: sí; primero dos aplausos sin cámara y
   cámara solo si hace falta; palma abierta vs «T» se decide con mediciones.
9. **Números de ayuda** del protocolo de crisis: el prototipo usa *4141 y 131
   (Chile); confirmar país y si se deja configurable.

### 20.2 Próximo paso técnico recomendado

1. Grabar voz real con `tools/record_voice.py` (20 llamadas + 20 frases
   parecidas, en silencio y con música) y comparar gramáticas y verificación
   con los mismos WAV (§17.3).
2. En rama aparte, prototipar dos aplausos y comparar palma abierta vs «T»
   (aciertos, falsas activaciones, latencia, CPU), sin guardar imágenes
   (§6.5, §17.5).
3. Implementar fase 1 en Blood: `src/text.blood`, `src/features.blood`,
   `src/classifier.blood`, `src/router.blood`, con tests y `blood lint` limpio.
4. Implementar fase 2 (memoria, `knowledge`, reflexión, diálogo): incluir el
   flujo «no sé → decir que no sabe → preguntar → enseñar → guardar → usar» y
   los tests de conocimiento enseñado.
5. Helper de voz + acciones y prueba con micrófono real; el modo música y el
   modo gestual se integran solo si los experimentos los justifican.

---

## Apéndice A. Glosario

| Término | Significado |
|---|---|
| Wake word | Frase que despierta a la asistente («oye Neri»). |
| Slot | Dato extraído de la frase (app, prompt, proyecto). |
| Intención | Acción que el usuario quiere (`abrir_app`, `abrir_opencode`…). |
| NLG | Generación de lenguaje natural: aquí, gramática ponderada para respuestas. |
| Feature hashing | Convertir features de texto en un vector fijo con un hash. |
| Naive Bayes | Clasificador probabilístico que suma evidencia de features por clase. |
| Softmax | Normaliza puntuaciones en probabilidades que suman 1. |
| Bandido / Hedge | Algoritmo que sube o baja el peso de opciones según recompensa. |
| Efecto ELIZA | Atribuir comprensión a un programa que refleja frases y guarda contexto. |
| Episodio | Registro de un turno o acción en la memoria. |
| Conocimiento enseñado | Hecho, alias u orden que el usuario enseñó cuando Nerivia dijo «no sé»; se guarda en `knowledge.jsonl` o `profile.json`. |
| Modo gestual | Experimento opcional y apagado por defecto: dos aplausos (y quizá un gesto de palma o «T») para pausar la música y escuchar una orden, sin guardar imágenes. |
| Modo música | Uso de la referencia de audio del sistema (cancelación de eco) para oír a Nerivia mientras suena música. |
| RAG (aquí) | Recuperar recuerdos relevantes por similitud para usarlos en la respuesta. |

## Apéndice B. Referencias

- Proyectos OSS evaluados: [`docs/OSS.md`](OSS.md)
- Atribuciones y licencias: [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md)
- Instalación: [`scripts/setup-tools.sh`](../scripts/setup-tools.sh)
- Dependencias Python: [`tools/requirements.txt`](../tools/requirements.txt)
- Blood: <https://github.com/anomalyco/blood>
- Vosk: <https://github.com/alphacep/vosk-api>
- faster-whisper: <https://github.com/SYSTRAN/faster-whisper>
- Piper: <https://github.com/OHF-Voice/piper1-gpl>
- Tracery: <https://github.com/galaxykate/tracery>
- HassIL: <https://github.com/home-assistant/hassil>
- Mumbles: <https://github.com/Vyeche/Mumbles>
- blood-vad: <https://github.com/y0u-0/blood-vad>
- openWakeWord: <https://github.com/dscripka/openWakeWord>
- Wyoming: <https://github.com/OHF-Voice/wyoming>

## Apéndice C. Fuera de alcance

- **Nombre anterior «Eris»**: se descartó por sonar como «eres» y por coincidir
  con proyectos existentes; no se reutilizó código de ellos.
- **Publicación en GitHub**: ya publicada como `Vulpentag/nerivia-assistant`
  (open source MIT); CI y release quedan pendientes.
- **LLMs locales, modelos tipo B1/B2, Ollama, Whisper `small`**: descartados
  para el camino crítico por hardware y por diseño.
