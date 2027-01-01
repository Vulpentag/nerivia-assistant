# Progreso y guía para continuar

> **Última actualización:** 1 de enero de 2027 · **Estado orientativo:** ≈ 67 %
>
> El gráfico `progress.svg` resume esta tabla (actualizado el 1 de enero de 2027); la tabla de abajo es la fuente vigente.

Nerivia es un proyecto pequeño y vivo. Esta guía existe para que cualquier persona
(o una IA) sepa en pocos minutos **qué ya está hecho, qué está en curso y qué sigue**,
sin tener que leer todo el diseño antes de empezar.

<p align="center">
  <img src="../assets/svg/progress.svg" alt="Progreso del proyecto Nerivia (instantánea anterior)" width="100%">
</p>

## Cómo leer esta guía

| Símbolo | Significado |
|---|---|
| ✅ | Hecho y verificado (con pruebas o con uso real). |
| 🟡 | Funciona, pero tiene huecos conocidos o falta probarlo más. |
| ⬜ | Pensado y diseñado; todavía no está implementado. |

El porcentaje global es un **promedio simple de las áreas**, solo para dar una idea
visual del avance; no es una métrica exacta.

## Estado en una vista

| Área | Avance | Estado | Siguiente paso |
|---|---:|:---:|---|
| **Fase 0 · Base, herramientas y docs** | 100 % | ✅ Completado | Mantener documentación al día. |
| **Prototipo de voz** | 80 % | 🟡 En curso | Negativas reales, «hey neri» y captura de la orden tras el wake. |
| **Núcleo probabilístico** | 50 % | 🟡 En curso | Prototipo con features, Naive Bayes, router, ELIZA, crisis, semilla desde plantillas, confirmación provisional y memoria JSONL en CLI; faltan umbrales calibrados e integración con voz. |
| **Memoria y conocimiento** | 95 % | 🟡 En curso | JSONL con permisos 600, correcciones y borrado append-only, conectado al núcleo y al chat; conocimiento enseñado, alias en `profile.json`, órdenes en `orders.jsonl`, lanzador con lista cerrada en `apps.json` y registro auditable de acciones en `audit.jsonl`; corrección/olvido de un hecho desde CLI y chat, «olvida lo que sabes de mí» confirmado, compactación explícita, poda determinista por antigüedad/baja importancia con `--confirmar` y búsqueda en disco con respaldo por similitud coseno. |
| **Voz + acciones seguras** | 40 % | 🟡 En curso | Capturar órdenes tras el wake, conectar el lanzador con la voz y puente con OpenCode. |
| **Producto y publicación** | 35 % | 🟡 En curso | Config TOML, logs estables, activar CI y release v0.1 (servicio systemd de usuario ya está; el workflow queda como plantilla). |

## ✅ Hecho y verificado

- [x] **Fase 0 completada:** análisis del equipo, elección de herramientas, Blood 0.0.27,
      Python 3.12 en `~/.local/share/nerivia/venv`, modelos Vosk/Whisper/Piper.
- [x] **Núcleo determinista en Blood:** `src/intents.blood` (plantillas de frase),
      `src/nlg.blood` (gramática ponderada), `src/wake.blood` (`oye/hola/hey neri`) y
      `src/voz.blood` (respuestas habladas).
- [x] **Prototipo de núcleo probabilístico en Blood:** `src/features.blood`,
      `src/classifier.blood`, `src/router.blood`, `src/reflection.blood`,
      `src/memoria.blood` y `src/nucleo.blood`; CLI `nerivia nucleo "<frase>"`.
      **121 tests** en Blood en verde (`blood check` y `blood test`). Alcance y límites
      reales en [NUCLEO.md](NUCLEO.md): memoria de trabajo en RAM y persistente en
      CLI, pesos del router fijos, sin conexión con voz ni ejecución de OpenCode.
- [x] **Chat en Blood y maqueta visual:** `src/chat.blood` (sesión, historial,
      comandos locales, conexión JSONL y flujo de enseñanza) y CLI
      `nerivia chat ["<frase>"]`; maqueta gráfica sin red en
      `prototipo/chat/index.html` documentada en [CHAT-UI.md](CHAT-UI.md).
- [x] **Conocimiento enseñado («no sé → enséñame»):** `src/knowledge.blood` con
      `knowledge.jsonl` + `knowledge.schema.json` (modo 600), búsqueda exacta
      normalizada y por coseno con umbral alto, y CLI
      `nerivia conocimiento listar|buscar|ensenar|ruta`. El chat pregunta
      «No lo se. ¿Me lo enseñas?», guarda la respuesta y la recupera en otro
      proceso; una crisis durante la espera tiene prioridad y no guarda nada.
      Documentado en [CONOCIMIENTO.md](CONOCIMIENTO.md). Corrección de
      respuesta/pregunta y borrado lógico con líneas nuevas vía
      `nerivia conocimiento corregir|borrar`; desde el chat, «no es eso, es X»
      corrige y «olvida eso» borra el último hecho enseñado respondido en la
      sesión. «Olvida lo que sabes de mí» confirmado en el chat o con
      `nerivia olvidar --confirmar` borra físicamente memoria, conocimiento y
      perfil. `nerivia memoria compactar <N> --confirmar` y
      `nerivia conocimiento compactar --confirmar` son compactaciones
      explícitas atómicas con permisos `600`, y poda determinista por
      antigüedad/baja importancia con confirmación explícita
      (`nerivia memoria podar`).
- [x] **Búsqueda semántica sobre disco:** `search_semantic` en
      `src/memoria_disco.blood` (coseno del vector hash, umbral 0.42, hasta 5
      resultados) como respaldo de `nerivia memoria buscar` y de la búsqueda de
      notas del núcleo (filtrando stopwords). Es similitud lexical, no
      comprensión semántica; documentada en [MEMORIA.md](MEMORIA.md).
- [x] **Servicio systemd de usuario:** `scripts/install-service.sh` escribe
      `~/.config/systemd/user/nerivia.service` con `blood run -- run`,
      `Restart=on-failure` y logs por journald; soporta `--now` y
      `--uninstall`. Probado con directorio temporal; falta probar el servicio
      real con micrófono. Documentado en [SERVICIO.md](SERVICIO.md).
- [ ] **CI en GitHub Actions:** workflow listo en `docs/ci-workflow.yml`
      (Blood 0.0.27 fijado, `blood check`, `blood test` y `blood lint`
      informativo). No se pudo subir a `.github/workflows/` porque el token de
      `gh` no tiene scope `workflow`; pendiente de copiarlo cuando el usuario
      autorice ese scope.
- [x] **Poda por antigüedad y baja importancia:** `Store.prune` en
      `src/memoria_disco.blood` y CLI
      `nerivia memoria podar [--dias N] [--importancia-min X] [--max N] [--confirmar]`.
      Descarta solo episodios antiguos con baja importancia y recorta al
      límite de episodios; conserva siempre hechos, pesos, correcciones y
      borrados. Sin `--confirmar` es un ensayo; nunca borra fechas inválidas.
      No corre en segundo plano: el usuario decide con un comando explícito.
      Documentado en [MEMORIA.md](MEMORIA.md).
- [x] **Órdenes seguras enseñadas:** `src/orders.blood` con `orders.jsonl`
      (modo 600), validación de intenciones (`abrir_app`, `continuar`),
      búsqueda exacta normalizada y CLI `nerivia ordenes`. En el chat,
      «Cuando te diga pon música, abre Spotify» guarda la orden y la frase se
      resuelve en el mismo proceso o en otro; crisis y acciones no permitidas
      no guardan nada. Documentado en [ORDENES.md](ORDENES.md).
- [x] **Lanzador de apps con lista cerrada:** `src/launcher.blood` con
      `apps.json` (modo 600), binarios absolutos restringidos a `/bin`,
      `/usr/bin` y `/usr/local/bin`, alias únicos, validación estricta y
      lanzamiento sin shell en proceso separado (`std.sys.command` + `spawn_io`
      + `detach`). En el chat, «Abre Firefox» pide `¿Confirmas? (si/no)` solo
      si está en la lista; negativa y crisis cancelan sin lanzar. CLI
      `nerivia apps listar|agregar|quitar|abrir --confirmar|ruta`.
      Documentado en [APPS.md](APPS.md). No resuelve `.desktop` ni está
      conectado a voz/OpenCode.
- [x] **Registro auditable de acciones:** `src/audit.blood` con `audit.jsonl`
      (modo 600, append-only) registra lanzamientos `ok`/`error` y negativas
      `denegada` desde chat y CLI, sin guardar conversaciones ni crisis. CLI
      `nerivia auditoria listar|buscar|ruta`; `olvidar --confirmar` también lo
      vacía. Documentado en [AUDITORIA.md](AUDITORIA.md).
- [x] **Semilla NB desde plantillas y confirmación:** `intents.blood` genera
      ejemplos etiquetados desde sus plantillas (hasta 8 por intención) y
      `nucleo.blood` los usa para sembrar Naive Bayes; `needs_confirmation`
      marca órdenes dudosas sin plantilla con umbrales provisionales
      (`CONF_MIN`, `MARGIN_MIN`) y la CLI muestra `confirmacion: si`.
- [x] **Red de seguridad de crisis en Blood:** `src/crisis.blood`, integrada
      antes de ELIZA en `nucleo.respond` y en el chat; estado de sesión, frases
      hechas y teléfonos de Chile (`*4141`, `131`). Portada del boceto Python,
      con 5 pruebas nuevas. Sigue siendo una lista de expresiones y requiere
      revisión con formación en salud mental.
- [x] **Memoria persistente JSONL:** `src/memoria_disco.blood` con
      `memoria.jsonl` + `memoria.schema.json` (modo 600), escritura atómica,
      correcciones y borrado por líneas nuevas, validación de `write_mode` y CLI
      `nerivia memoria listar|buscar|hecho|episodio|corregir|borrar|exportar|ruta`.
      Documentado en [MEMORIA.md](MEMORIA.md). Conectada al núcleo y al chat de
      CLI: carga registros vigentes y guarda cada turno normal (los de crisis no).
- [x] **Perfil y alias de apps:** `src/profile.blood` con `profile.json`
      (modo 600), validación, alias normalizados, confirmaciones y CLI
      `nerivia perfil mostrar|alias|borrar|ruta`. El chat pregunta «¿Que
      aplicacion es?», guarda el alias y lo resuelve en el mismo chat o en otro
      proceso; crisis y cancelación no guardan nada. Documentado en
      [PERFIL.md](PERFIL.md). Sin lanzador real de apps todavía.
- [x] **Olvido total confirmado:** frase «olvida lo que sabes de mí» en el
      chat (pide `sí/no`) y `nerivia olvidar --confirmar`. Vacía físicamente
      `memoria.jsonl` y `knowledge.jsonl`, deja `profile.json` sin alias y
      limpia la memoria de trabajo RAM y el estado de crisis del núcleo. Una
      crisis durante la confirmación no borra nada.
- [x] **CLI de Blood:** `parse`, `say`, `wake`, `nucleo`, `chat`, `memoria`,
      `conocimiento`, `perfil`, `olvidar`, `mic`, `run` y `diagnose` en `main.blood`.
- [x] **Instalador local sin `sudo`:** `scripts/setup-tools.sh` instala Blood, `uv`,
      Python 3.12, dependencias fijadas y modelos en `~/.local/share/nerivia/`.
- [x] **Helper de voz:** `tools/nerivia_voice.py` captura con `pw-record`, descarta la
      saturación inicial del micrófono, propone candidatos con Vosk, verifica con Whisper
      `tiny`, habla con Piper + `pw-play`, habla JSONL con Blood y se limpia tras hablar
      para no despertarse con su propia voz.
- [x] **Probado en vivo con voz real:** con micrófono de audífonos con cable se reconoció
      «Oye Neri» en 3 de 3 llamadas y Nerivia respondió «¿Sí? Dime.» (Whisper `tiny`
      confianza 0,50–0,59). Mediciones y límites en
      [PROTOTIPO-VOZ.md](PROTOTIPO-VOZ.md).
- [x] **Boceto Python:** `prototipo/nerivia_mono.py` con ELIZA, red de seguridad de
      crisis y muestreo de Thompson; pruebas en `prototipo/test_nerivia.py`.
- [x] **Grabador de voz real:** `tools/record_voice.py` (20 llamadas + 20 frases
      parecidas, en silencio y con música; WAV fuera del repo).
- [x] **Documentación:** filosofía, diseño completo, matemáticas, prototipo de voz,
      voz del dueño, análisis del PC, OSS y guía para IA en `docs/`.
- [x] **Publicación:** repo público
      [Vulpentag/nerivia-assistant](https://github.com/Vulpentag/nerivia-assistant) con
      licencia MIT, atribuciones, descripción, temas y README con portada.

## 🟡 En curso: qué sigue, en orden

### 1. Cerrar el prototipo de voz (prioridad alta)

**Qué falta**

1. **Negativas reales:** «oye nada», «hola clara», frases parecidas, a media voz, con
   ruido y con música. Confirmar que Whisper no acepta falsos positivos tras quitar
   «nada» de la gramática de Vosk.
2. **«Hey neri»:** con voz real Whisper `tiny` confundió «hey» con la frase de wake.
   Probar `--verify-model base` o ajustar la normalización/verificación.
3. **Capturar la orden después del wake:** hoy Nerivia solo responde «¿Sí? Dime.» y no
   escucha la orden siguiente. Hace falta bucle de escucha tras el wake y dictado con
   `faster-whisper base`.
4. **Elegir bien el micrófono:** al reconectar audífonos, PipeWire puede volver al
   micrófono interno (en el Acer de desarrollo no capta sonido). Avisar o elegir la
   entrada con señal.
5. **Medir latencia** de punta a punta y documentarla.

**Archivos clave:** `tools/nerivia_voice.py`, `src/wake.blood`, `src/voz.blood`,
`main.blood`, `tools/test_nerivia_voice.py`, `docs/PROTOTIPO-VOZ.md`.

**Cómo probar**

```sh
blood run -- wake "Oye Neri"
blood run -- diagnose
blood run -- run --debug
~/.local/share/nerivia/venv/bin/python tools/test_nerivia_voice.py
```

**Criterio de terminado:** negativas sin falsos positivos, «Hey Neri» aceptado, una
orden corta («abre Firefox») capturada después del wake y documentada en
`docs/PROTOTIPO-VOZ.md`.

### 2. Consolidar el prototipo de núcleo probabilístico

**Ya hay:** prototipo verde en Blood con features hasheadas, Naive Bayes online +
plantillas, softmax, router de especialistas, charla ELIZA, memoria episódica en RAM
y 31 pruebas nuevas. Ver [NUCLEO.md](NUCLEO.md).

**Qué falta:** ampliar la semilla con frases reales y balancear clases, calibrar
los umbrales con corpus real y un flujo de confirmación pendiente, añadir perfil y
olvido, y conectar el núcleo al helper de voz.

**Criterio de terminado:** una orden dudosa pide confirmación; lo enseñado sobrevive
a reinicios y se puede borrar; el turno de voz usa el núcleo; todo con pruebas en
Blood y documentado en [NUCLEO.md](NUCLEO.md).

### 3. Conectar memoria y «no sé → enséñame»

**Ya hay:** memoria episódica en RAM con recuperación por coseno × recencia ×
importancia, almacén JSONL persistente con permisos 600, correcciones y borrado
append-only, y conexión al núcleo/chat de CLI: carga hechos y episodios vigentes
y guarda cada turno normal ([MEMORIA.md](MEMORIA.md)).

**Qué falta:** conectar el lanzador con voz y ampliar la auditoría cuando
existan más acciones (OpenCode, etc.). Decisiones abiertas en [DISENO.md](DISENO.md) (§19–§20).

**Criterio de terminado:** enseñar un hecho o alias por texto/voz, recuperarlo en otra
sesión y poder borrarlo con confirmación.

## ⬜ Lo que tenemos pensado hacer

### Fase 1 · Núcleo probabilístico (prototipo hecho; falta consolidar)

- [x] `src/features.blood`: vector hash de features de texto.
- [x] `src/classifier.blood`: Naive Bayes online, plantillas y softmax.
- [x] `src/router.blood`: router de especialistas y decisión por puntuación.
- [x] `src/reflection.blood`, `src/memoria.blood`, `src/nucleo.blood`: turno integrado.
- [x] Red de seguridad de crisis portada a Blood (`src/crisis.blood`).
- [x] Memoria JSONL conectada al núcleo y al chat de CLI.
- [x] Conocimiento enseñado con flujo «no sé → enséñame».
- [x] Perfil local y alias de apps en `profile.json`.
- [ ] Umbrales calibrados con corpus real y voz; auditoría ampliable a nuevas acciones.

### Fase 2 · Memoria, conocimiento y conversación

- `memory`, `knowledge`, `reflection`, `learner`, `style` y `dialogue`.
- Persistencia local (JSON/JSONL legible; binario solo si se decide y se mide).
- «No sé» honesto, enseñanza guiada, reflejo estilo ELIZA, pesos que aprenden con
  recompensas, olvido gradual.

### Fase 3 · Voz y acciones seguras

- Dictado de órdenes después del wake y búsqueda/confirmación de resultados.
- Lanzador de apps en **lista cerrada** (sin shell dictado por voz): prototipo
  en `src/launcher.blood` con `apps.json` y confirmación `sí/no`; falta
  conectarlo a voz y soportar `.desktop`.
- Puente con OpenCode: `opencode run --format json --session <id> "<prompt>"`, en el
  proyecto, **sin `--auto` por defecto** y con confirmación por teclado/clic.
- Confirmación explícita para acciones delicadas y para borrar memoria.

### Fase 4 · Producto

- `~/.config/nerivia/config.toml` (apps, voces, teléfonos de ayuda, permisos).
- CLI de memoria (`nerivia memory list|teach|forget|export`): ya existe como
  `nerivia memoria ...` en JSONL.
- Servicio systemd de usuario: unidad instalable con
  `scripts/install-service.sh`; el bucle de voz continuo depende de validar el
  micrófono.
- Logs comprensibles y modo diagnóstico estable.

### Fase 5 · Publicación y calidad

- [ ] CI en GitHub Actions con `blood check`, `blood test` y `blood lint`
      informativo: plantilla en `docs/ci-workflow.yml` (Bloqueo: scope
      `workflow` del token de `gh`).
- Ejemplos de uso, release **v0.1** y entrada en `awesome-blood`.
- Medir y documentar rendimiento en hardware modesto.

### Ideas opcionales / aparcadas

- **Voz del dueño** como filtro de confianza (nunca como llave de seguridad): propuesta
  en [VOZ-DUENO.md](VOZ-DUENO.md).
- **Modo música/gestos** (dos aplausos + palma abierta o «T», sin guardar imágenes):
  prototipo en la rama local `prototipo/gestos`, sin fusionar; faltan manos y música
  reales (en esa rama está `docs/EXPERIMENTO-GESTOS.md`).
- **Soporte de modelo** (backend de probabilidades/lenguaje enchufable): otra versión;
  formato sin decidir, no se implementa aquí. Solo se considerará después de
  una prueba de rendimiento del proyecto con un mes de uso real.

### Metas futuras (exploratorias, después de validar Linux)

- **Windows:** porte posible una vez estable el núcleo en Linux. Requiere
  reemplazar la capa de audio (PipeWire/`pw-record`/`pw-play` por WASAPI),
  empaquetado y servicio nativo; Vosk/faster-whisper/Piper ya son
  multiplataforma.
- **Android:** salto mayor (servicio en primer plano, permisos de micrófono,
  batería, sin PipeWire/systemd). Lo realista es un cliente aparte que
  comparta protocolo/lógica con el núcleo, no el mismo daemon. Empaquetado
  pensado para llegar a la mayoría de dispositivos (ARM64/ARMv7 y otras ABI
  según haga falta, en APK/AAB).
- **Android TV:** versión aparte para salón/TV, con control por voz y foco en
  acciones remotas; depende de que la base de Android exista.
- **Ecosistema propio (opcional):** cuando Linux, Windows y Android tengan
  releases estables, explorar coordinación entre dispositivos en la misma red
  WiFi con autorización explícita en cada equipo. Sin nube y sin confianza
  implícita.
- **Interfaz gráfica (GUI):** planificada para facilitar el chat con Neri y
  la configuración (voz, personalidad, velocidad, verificador), sin reemplazar
  la CLI. Se prioriza cuando haya releases estables.
- **Condición:** primero Linux pre-alpha usable y la prueba de rendimiento
  de un mes; sin eso no se abre porte.

## 🧭 Cómo continuar (para una persona tercera)

### 1. Preparar el entorno

```sh
git clone https://github.com/Vulpentag/nerivia-assistant.git
cd nerivia
./scripts/setup-tools.sh
export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"
blood check && blood lint && blood test
```

Para el micrófono se usa PipeWire (`pw-record`, `pw-play`). Detalles y solución de
problemas en [PROTOTIPO-VOZ.md](PROTOTIPO-VOZ.md).

### 2. Leer en este orden

1. [FILOSOFIA.md](FILOSOFIA.md) — qué es Nerivia, qué no es y sus principios.
2. Este archivo — qué está hecho y qué sigue.
3. [DISENO.md](DISENO.md) — arquitectura, fases y decisiones.
4. [PROTOTIPO-VOZ.md](PROTOTIPO-VOZ.md) — cómo funciona la voz hoy.
5. [PARA-IA.md](PARA-IA.md) — resumen operativo para continuar con una IA.

### 3. Reglas del proyecto

- **Local y ligero:** sin nube, sin LLM y sin GPU en el camino crítico. Helpers Python
  externos solo para audio/STT/TTS.
- **Honestidad:** si no sabe, lo dice y pregunta; no finge ser humana.
- **Privacidad:** no guardar audio, imágenes ni vídeo; datos y pesos en local y
  borrables.
- **Seguridad:** sin shell arbitraria dictada por voz; acciones en lista cerrada;
  confirmación para lo delicado.
- **Crisis con cuidado:** la red de seguridad actual es una lista de expresiones;
  requiere revisión con formación en salud mental y confirmar país/teléfonos.
- **Cambios pequeños y verificables:** un cambio por vez, con prueba y documentación.

### 4. Flujo de trabajo

```sh
# Crear una rama para el experimento o función
git switch -c prototipo/mi-cambio

# Editar y probar
blood check && blood lint && blood test

# Confirmar y subir
git add -A
git commit -m "Describir el cambio"
git push -u origin prototipo/mi-cambio
```

`main` debe quedar siempre verde y con la documentación coherente. Las ramas
experimentales (como `prototipo/gestos`) no se fusionan hasta tener datos reales.

### 5. Dónde tocar según la tarea

| Tarea | Archivos principales | Verificación |
|---|---|---|
| Plantillas de órdenes | `src/intents.blood`, `main.blood` | `blood test` |
| Respuestas habladas / NLG | `src/nlg.blood`, `src/voz.blood` | `blood test` |
| Wake por texto | `src/wake.blood` | `blood test` |
| Wake por voz / audio | `tools/nerivia_voice.py`, `tools/test_nerivia_voice.py` | `tools/test_nerivia_voice.py`, `blood run -- run --debug` |
| Núcleo probabilístico | nuevo `src/features.blood`, `classifier.blood`, `router.blood` | `blood test` + documentos |
| Memoria / conocimiento | nuevo `src/memory.blood`, `knowledge.blood` | `blood test` + prueba manual |
| Acciones / OpenCode | `src/launcher.blood`, `main.blood`, `tools/` | `blood test` + `blood run -- apps ...` |
| Servicio / CI | `scripts/install-service.sh`, `.github/workflows/ci.yml` | `sh -n`, prueba con `NERIVIA_SYSTEMD_DIR` temporal, revisar Actions |
| Documentación / diseño | `README.md`, `docs/` | revisar enlaces y coherencia |

### 6. Antes de dar algo por terminado

- [ ] `blood check` OK, `blood lint` sin avisos y `blood test` en verde.
- [ ] Pruebas del helper (`tools/test_nerivia_voice.py`) y del boceto Python OK si se tocaron.
- [ ] Sin audio, modelos, rutas personales ni secretos dentro del repo.
- [ ] Documentación actualizada (README, `docs/PROTOTIPO-VOZ.md` o `docs/PROGRESO.md`).
- [ ] Si cambia el estado de una fase, actualizar la tabla de progreso y
      `assets/svg/progress.svg`.

## 🏷️ Versionado

Política de versiones (SemVer, `0.x.y`, alpha/beta/rc) y criterio por etapa:
**[VERSIONADO.md](VERSIONADO.md)**. Aún no se publica la primera release.

## ❓ Decisiones abiertas

Están en [DISENO.md §19–§20](DISENO.md): Thompson vs Hedge, JSON/JSONL vs binario,
permisos de OpenCode, orden fino de las fases, olvido/recompensas, cómo calcular la
confianza del dictado, contrato del clasificador, entropía, hábitos, búfer de audio,
protocolo helper–Blood, ELIZA completo y números de ayuda de crisis.
