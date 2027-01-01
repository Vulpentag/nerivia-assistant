# Guía para una IA que continúe Nerivia
Leer: PROGRESO.md (estado y que sigue), este archivo, DISENO.md, MATEMATICAS.md y FILOSOFIA.md.

## Estado
Repo local `~/nerivia` con git. En `main`: intenciones, NLG, wake y voz en Blood
(19 tests), CLI con `parse`, `say`, `wake`, `mic`, `run` y `diagnose`, prototipo
Python `prototipo/nerivia_mono.py`, grabador `tools/record_voice.py`, helper
`tools/nerivia_voice.py` con sus pruebas y documentación.
En la rama `prototipo/gestos`: experimento opcional de dos aplausos + cámara
(sin fusionar).

El prototipo de voz escucha con Vosk/Whisper y responde con Piper. Probado en
vivo con voz real usando el **micrófono de audífonos con cable** (el micrófono
interno del Acer Aspire A315-42 no capta sonido): con el nombre anterior se
reconoció «oye nara» y «hola nara» el 31-12-2026; con el nombre actual,
«Oye Neri» se reconoció en tres de tres llamadas el 1-1-2027 y el usuario oyó
la respuesta. El helper descarta la saturación inicial del micrófono (2–4 s),
suprime la entrada tras hablar para no despertarse con su propia voz y la
gramática Vosk no incluye «nada» como competidor. Faltan negativas reales con
ruido/música y revisar «hey neri». El soporte de modelo queda para otra versión
(formato sin decidir). Lo demás es propuesto.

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
4. Fijar permisos explícitos de OpenCode.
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
2. "No sé, enséñame" con memoria.
3. Clasificador, Thompson y hábitos, con tests.
4. Voz y acciones.

## Voz del dueño
Ver VOZ-DUENO.md (propuesta). Borrar memoria y OpenCode exigen confirmación con teclado o clic.
