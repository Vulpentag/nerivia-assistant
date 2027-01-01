# Reconocer la voz del dueño (propuesta, sin probar)

## A favor
- Reduce activaciones por otras personas, visitas o la televisión.
- Es local y encaja con "Nerivia vive en tu equipo".
- Vosk tiene modelo de hablante (vosk-model-spk-0.4, unos 14 MB) que entrega un vector de voz
  y puede añadirse a un reconocedor con gramática.

## En contra
- Una grabación o una voz clonada pueden engañarlo.
- Con resfriado, ruido o frases muy cortas ("oye Neri") puede rechazar al dueño o aceptar a otro.
- La huella de voz es un dato biométrico.
- Usa una red neuronal preentrenada: revisar la decisión D7.

## Regla
La voz es un filtro, no una llave.

| Acción | Requisito |
|---|---|
| Charlar, abrir apps | Voz reconocida |
| Tarea de OpenCode, borrar memoria | Voz reconocida + confirmación con teclado o clic |
| Shell libre | Nunca |

## Registro
1. Opcional y con permiso. Pedir unas 10 frases variadas, de varios segundos.
2. Guardar la media de los vectores con permisos 0600. No guardar el audio.
3. Comparar la orden completa (no solo el wake) por similitud coseno.
4. Si hay duda, no ejecutar acciones sensibles.
5. Volver a registrar o borrar desde el teclado, nunca solo por voz.

## Prueba antes de adoptarlo
Medir con el dueño y otras personas, con y sin ruido, y con una grabación del dueño:
falsos rechazos y falsas aceptaciones. Fijar el umbral con esos datos.
