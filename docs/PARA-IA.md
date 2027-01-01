# Guía para una IA que continúe Nerivia
1. Leer PROGRESO.md (estado actual y que sigue)
2. Este archivo: cómo conectar Nerivia con OpenCode
3. DISENO.md (arquitectura completa)
4. MATEMATICAS.md (álgormites y límites)
5. FILOSOFIA.md (principios)

## Estado
Repo local `~/nerivia` con git. En `main`: intenciones, NLG, wake y voz en Blood
(121 tests), prototipo de núcleo probabilístico en Blood (`src/features.blood`,
`classifier.blood`, `router.blood`, `reflection.blood`, `memoria.blood`,
`crisis.blood`,
`nucleo.blood`; ver `docs/NUCLEO.md`), memoria JSONL persistente
(`src/memoria_disco.blood`; ver `docs/MEMORIA.md`) conectada al núcleo y al chat
de CLI (carga recuerdos y guarda episodios salvo crisis), conocimiento enseñado
(`src/knowledge.blood`; ver `docs/CONOCIMIENTO.md`) con flujo «no sé → enséñame»
en el chat, perfil y alias de apps (`src/profile.blood`; `profile.json`,
`docs/PERFIL.md`), red de crisis portada (`src/crisis.blood`), CLI con `parse`,
`nucleo`, `chat`, `memoria`, `conocimiento`, `perfil`, `ordenes`, `apps`, `olvidar`, `say`, `wake`,
`config`, `mic`, `run` y `diagnose`, prototipo Python
`prototipo/nerivia_mono.py`, grabador `tools/record_voice.py`, helper
`tools/nerivia_voice.py` con sus pruebas y documentación.
En la rama `prototipo/gestos`: experimento opcional de dos aplausos + cámara
(sin fusionar).

El prototipo de voz escucha con Vosk/Whisper y responde con Piper. Probado en
vivo con voz real usando un micrófono de audífonos con cable: con el nombre
anterior se reconoció «oye nara» y «hola nara» el 31-12-2026; con el nombre
actual, «Oye Neri» se reconoció en tres de tres llamadas el 1-1-2027 y el
usuario oyó la respuesta. El helper descarta la saturación inicial del
micrófono (2–4 s), suprime la entrada tras hablar para no despertarse con su
propia voz y la gramática Vosk no incluye «nada» como competidor. Faltan
negativas reales con ruido/música y revisar «hey neri». El soporte de modelo
queda para otra versión (formato sin decidir). Lo demás es propuesto.

## Sistema
```mermaid
flowchart LR
  V[Voz] --> W[Wake en dos etapas] --> S[Dictado] --> C[Núcleo Blood]
  C --> I[Intención] --> A[Acción segura]
  C --> R[Charla reflexiva]
  C --> N[No sé, enséñame]
  A --> T[Voz Piper]
  R --> T
  N --> T
  C <--> M[(Memoria local)]
```

## Bucle de aprendizaje
```mermaid
flowchart LR
  P[Proponer] --> U[Usuario valora o enseña] --> G[Guardar] --> O[Olvidar poco a poco] --> P
```

## Reglas
- Sin LLM, sin nube, sin shell dictado por voz.
- No inventar; decir "no sé". No fingir ser humana.
- Reflejar sobre el texto con tildes.

## Cambios propuestos sobre DISENO.md (aún no aplicados)
1. Grabar en búfer continuo para no perder la orden dicha junto al wake.
2. Muestreo de Thompson en lugar de Hedge; reescribir el criterio de §12.3.
3. Definir cómo se calcula la confianza del dictado.
4. **Fijar permisos explícitos de OpenCode:** Neri nunca ejecuta `--auto`; siempre
   construye `opencode run --format json --session <id> "<prompt>"` y espera
   confirmación explícita (tecla Enter o clic) antes de proceder. Ver
   [src/opencode.blood](src/opencode.blood) y la sección "Conexión con OpenCode"
   en la guía para IAs.
5. Unificar las fases entre OSS.md y DISENO.md.

## Almacenamiento binario (propuesta)
- Binario para conteos, pesos y episodios; comando `nerivia export` a JSON para revisarlos.
- Cabecera: "NERIVIA", versión (u16), tipo (u16). Registro: longitud (u32), datos, CRC32.
- Enteros little-endian, texto UTF-8.
- Guardar en archivo temporal y renombrar, para no corromper datos.
- "Olvida" borra también temporales y copias.
- Comprobar antes qué permite Blood 0.0.27 con archivos binarios. Medir contra JSON.
- Cambia la decisión D10: requiere confirmación del equipo.

## Orden de trabajo
1. Probar negativas de wake con voz real (silencio, ruido, música) y el dictado
   posterior al wake; el micrófono interno del portátil no funciona, usar
   audífonos con micrófono o entrada externa.
2. Release v0.1 (config TOML, logs estables) o ampliar auditoría a futuras
   acciones. La auditoría de acciones, la búsqueda por similitud coseno en
   disco, el servicio systemd de usuario y la plantilla de CI en
   `docs/ci-workflow.yml` (bloqueada por el scope `workflow` del token de `gh`)
   ya existen, igual que el flujo «no sé → enséñame», la corrección y el olvido
   de hechos desde CLI/chat, los alias, las órdenes seguras, el lanzador de
   apps con lista cerrada, el olvido total, la compactación explícita y la poda
   determinista de memoria.
3. Clasificador, Thompson y hábitos, con tests.
4. Voz y acciones.

## Voz del dueño
Ver VOZ-DUENO.md (propuesta). Borrar memoria y OpenCode exigen confirmación con teclado o clic.

### Conexión con OpenCode

Cuando una persona lanza OpenCode manualmente (fuera de Nerivia), Neri puede
aconsejar o pasar el prompt textual. El flujo es:

1. El usuario dice o escribe un prompt para OpenCode (p. ej. `"abre OpenCode y
   escribe una función en Blood que sume dos números"`).
2. Neri usa `extract_prompt()` (ver [src/opencode.blood](src/opencode.blood)) para
   obtener solo el texto dictado: `"una función en Blood que sume dos números"`.
3. Neri construye `opencode run --format json --session <id> "<prompt>"` y **no**
   incluye `--auto` por defecto.
4. El sistema OpenCode se ejecuta en una sesión aislada, sin acceso a los datos
   sensibles de Nerivia por defecto.
5. Si la acción es delicada (borrar memoria, cambiar configuración crítica), Neri
   pide confirmación por teclado/clic antes de proceder.

Este diseño garantiza que OpenCode nunca se ejecute por voz descontextualizada y
siempre bajo supervisión explícita humana.
