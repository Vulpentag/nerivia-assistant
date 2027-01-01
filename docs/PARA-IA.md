# Guía para una IA que continúe Nara
Leer: este archivo, DISENO.md, MATEMATICAS.md y FILOSOFIA.md.

## Estado
Repo local `~/nara` con git. En `main`: intenciones, NLG y CLI en Blood (13 tests),
prototipo Python `prototipo/nara_mono.py`, grabador `tools/record_voice.py` y docs.
En la rama `prototipo/gestos`: experimento opcional de dos aplausos + cámara.
En la rama `prototipo/voz`: prototipo básico de voz (19 tests en Blood):
`src/wake.blood`, `src/voz.blood`, `tools/nara_voice.py` y
`tools/test_nara_voice.py`; escucha con Vosk/Whisper, responde con Piper y falta
probar con voz humana real. El soporte de modelo queda para otra versión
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
- Binario para conteos, pesos y episodios; comando `nara export` a JSON para revisarlos.
- Cabecera: "NARA", versión (u16), tipo (u16). Registro: longitud (u32), datos, CRC32.
- Enteros little-endian, texto UTF-8.
- Guardar en archivo temporal y renombrar, para no corromper datos.
- "Olvida" borra también temporales y copias.
- Comprobar antes qué permite Blood 0.0.27 con archivos binarios. Medir contra JSON.
- Cambia la decisión D10: requiere confirmación del equipo.

## Orden de trabajo
1. Probar wake y dictado con voz real.
2. "No sé, enséñame" con memoria.
3. Clasificador, Thompson y hábitos, con tests.
4. Voz y acciones.

## Voz del dueño
Ver VOZ-DUENO.md (propuesta). Borrar memoria y OpenCode exigen confirmación con teclado o clic.
