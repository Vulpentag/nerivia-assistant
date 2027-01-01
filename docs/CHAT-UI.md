# Prototipo de interfaz gráfica para chat

> **Estado:** maqueta visual funcional en HTML/CSS/JS, sin conexión con el
> núcleo Blood. Sirve para validar diseño, flujo y tono antes de integrar una
> UI nativa o un puente local.

## Abrir la maqueta

No necesita servidor ni dependencias. Abre el archivo en un navegador:

```sh
xdg-open prototipo/chat/index.html
```

O arrástralo a una pestaña del navegador. Todo corre en el navegador; no hace
peticiones de red, no guarda datos al recargar y no envía nada a ningún sitio.

## Qué incluye

- **Paleta del proyecto:** crema `#F7F3E8`, tinta `#1F1D1B` y acento
  `#B5533C`; sin degradados, brillos, 3D, robots, cerebros ni ondas.
- **Tres zonas:** lateral con frases de prueba, conversación con burbujas y
  panel de límites («qué es real / qué es maqueta»).
- **Flujo de chat:** historial local en memoria, campo de texto, botón Enviar
  y chips con frases de ejemplo.
- **Comandos locales:** `/ayuda`, `/historial`, `/memoria` y `/limpiar`.
- **Respuestas simuladas:** reglas sencillas en JavaScript que imitan la
  decisión del prototipo Blood (`orden`, `opencode`, `charla`, `memoria`,
  `desconocido`).
- **Diseño adaptable:** en pantallas estrechas se oculta el panel lateral y la
  conversación ocupa todo el ancho.

## Qué es real y qué no

| Real (en Blood) | Maqueta (en el navegador) |
|---|---|
| `src/nucleo.blood`: features, Bayes, router, ELIZA, memoria RAM | Respuestas simuladas con reglas JS |
| `src/chat.blood`: sesión, historial y comandos | Historial que se pierde al recargar |
| `src/memoria_disco.blood`: JSONL persistente y permisos 600, conectado al chat de CLI | No lee ni escribe la memoria local |

El prototipo de terminal en Blood ya existe y es real:

```sh
blood run -- chat "Abre Firefox, por favor"
printf 'Abre Firefox, por favor\nMe siento cansado\n/salir\n' | blood run -- chat
```

Ese chat de terminal guarda los turnos en `~/.local/share/nerivia/memoria.jsonl`
(salvo los de crisis) y los recupera en la siguiente ejecución. También usa
`knowledge.jsonl` para el flujo «no sé → enséñame» (ver
[CONOCIMIENTO.md](CONOCIMIENTO.md)) y `profile.json` para alias de apps (ver
[PERFIL.md](PERFIL.md)) y `orders.jsonl` para órdenes enseñadas
([ORDENES.md](ORDENES.md)). «Olvida lo que sabes de mí» pide confirmación y
borra los cuatro archivos y la memoria de la sesión. El lanzador de apps
([APPS.md](APPS.md)) usa `apps.json` aparte y pide confirmación `sí/no`. La maqueta HTML no lee
ninguno de esos archivos.

## Límites conocidos

- La maqueta **no** habla con `blood run -- chat`; las respuestas pueden
  divergir del núcleo real (por ejemplo, la red de crisis en Blood todavía no
  está portada a JavaScript).
- No atiende crisis ni sustituye acompañamiento humano; el aviso del panel
  lateral es informativo.
- No hay accesibilidad avanzada ni atajos de teclado más allá de tabulador y
  Enter.
- No hay backend HTTP ni IPC local todavía: abrir un puerto o socket requiere
  una decisión de seguridad y pruebas propias.

## Siguientes pasos

1. Definir un puente local seguro entre la UI y Blood (IPC de usuario o
   subproceso con protocolo JSONL, sin red externa).
2. Reutilizar las respuestas reales de `nerivia.chat` y mostrar el experto y
   las probabilidades en un panel opcional de depuración.
3. Conectar la memoria JSONL (`memoria.jsonl`) para listar/borrar recuerdos
   desde la interfaz con confirmación explícita.
4. Evaluar una UI nativa de Blood (`pkg/ui`) cuando el puente y el flujo estén
   estables; hoy priorizamos no romper el camino crítico.
