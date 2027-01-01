# Lanzador de aplicaciones (`apps.json`)

> **Estado:** prototipo funcional en Blood con pruebas. El lanzador abre
> únicamente aplicaciones de una **lista cerrada** definida por el usuario en
> `apps.json`, **sin shell** y pidiendo confirmación explícita `sí/no` en el
> chat. Todavía no se conecta con la voz ni abre entradas `.desktop`.

## Archivo

```text
~/.local/share/nerivia/apps.json
```

- Permisos `600`; escritura atómica.
- Ruta alternativa para pruebas: `NERIVIA_APPS=/ruta/apps.json`.
- `blood run -- apps ruta` muestra la ruta.

```json
{
  "schema": 1,
  "propietario": "usuario_local",
  "write_mode": "owner_only",
  "apps": [
    {
      "id": "firefox",
      "bin": "/usr/bin/firefox",
      "args": [],
      "label": "Firefox",
      "aliases": ["navegador"]
    }
  ]
}
```

Reglas de validación en código:

- `id` no vacío y sin repetir (comparado sin tildes ni mayúsculas).
- `bin` debe ser ruta absoluta, sin `..` ni saltos de línea, y vivir en
  `/bin/`, `/usr/bin/` o `/usr/local/bin/`.
- Los alias no pueden repetirse entre apps ni con el propio `id`.
- `write_mode` debe ser `owner_only` y `propietario` `usuario_local`.
- Nada de listas de argumentos se ejecuta por shell: se llama a
  `std.sys.command(bin)` con cada argumento separado y se lanza en proceso
  separado con `stdin`/`stdout`/`stderr` nulos.

## Uso en el chat

Si la aplicación pedida está en la lista cerrada:

```text
tú> Abre Firefox
nerivia> Voy a abrir firefox (/usr/bin/firefox). ¿Confirmas? (si/no)
tú> si
nerivia> Listo, abri firefox (pid 12345).
```

- Solo `sí` (o variantes aceptadas por `is_yes`) lanza la aplicación; cualquier
  otra respuesta cancela y responde `Vale, no abri nada.`.
- Si la app no está en `apps.json`, el chat mantiene la respuesta textual de
  siempre (`Vale, abriendo firefox.`) y no lanza nada.
- La red de crisis tiene prioridad: una frase de crisis durante la confirmación
  cancela el lanzamiento pendiente y responde con la ayuda.
- Los alias del perfil (`profile.json`) no dan permiso de ejecución: solo la
  lista cerrada de `apps.json` habilita el lanzamiento.

## Comandos

```sh
blood run -- apps listar
blood run -- apps agregar firefox /usr/bin/firefox navegador
blood run -- apps quitar firefox
blood run -- apps abrir firefox --confirmar
blood run -- apps ruta
```

`apps abrir` exige `--confirmar` en la línea de comandos; es una acción
explícita de la persona, no un atajo del chat.

## Límites actuales

- Solo se prueban binarios de las rutas permitidas; no se resuelven
  `.desktop`, Flatpak, Snap ni `xdg-open`.
- No se puede editar `label` ni `args` desde la CLI (sí desde `apps.json`).
- La confirmación es por turno de chat; no hay lista de confianza ni «recuerda
  que sí» permanente.
- No está conectado al prototipo de voz ni a OpenCode.
- Cada lanzamiento o negativa queda en `audit.jsonl` (ver
  [AUDITORIA.md](AUDITORIA.md)); `olvidar --confirmar` borra esa auditoría,
  pero no borra `apps.json` porque es configuración explícita del usuario.

## Pruebas

`src/launcher.blood` cubre validación, permisos `600`, duplicados, búsqueda por
alias, lanzamiento real de `/bin/true` y borrado de la lista. `src/chat.blood`
cubre la confirmación, la negativa, la cancelación por crisis y la no
interceptación de apps ausentes. `blood test` ejecuta todo junto (**120
pruebas**).
