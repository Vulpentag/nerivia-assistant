# CI y servicio systemd de usuario

> **Estado:** el instalador de la unidad systemd está en el repo y se probó con
> un directorio temporal; el workflow de CI está preparado como plantilla en
> `docs/ci-workflow.yml` pero **aún no está activo** porque el token de `gh` no
> tiene scope `workflow` para escribir `.github/workflows/`. El servicio arranca
> el bucle de voz prototipo (`blood run -- run`) y **todavía no se probó como
> servicio real con micrófono**.

## CI en GitHub Actions (plantilla)

Archivo plantilla: `docs/ci-workflow.yml`. Para activarlo, copiarlo a
`.github/workflows/ci.yml` y subirlo con un token que tenga scope `workflow`
(`gh auth refresh -s workflow` o desde la web de GitHub).

- Se dispara en `push` a `main` y en `pull_request`.
- Instala **Blood 0.0.27 fijado** con el instalador oficial
  (`https://blood-lang.org/install.sh --version 0.0.27`), sin `sudo` y sin
  instalar modelos de voz.
- Ejecuta `blood check` y `blood test` como pasos bloqueantes.
- Ejecuta `blood lint` como paso informativo (`continue-on-error`), porque
  todavía hay avisos conocidos de exports sin cablear y clones innecesarios.
- No hay secretos, red distinta a la descarga de Blood, ni datos personales.

## Servicio systemd de usuario

Requisitos: haber ejecutado `./scripts/setup-tools.sh` (Blood, Python, modelos)
y tener PipeWire en la sesión del usuario.

```sh
./scripts/install-service.sh          # escribe la unidad
./scripts/install-service.sh --now    # ademas habilita e inicia
journalctl --user -u nerivia.service -f
```

La unidad queda en `~/.config/systemd/user/nerivia.service` con:

- `WorkingDirectory` = ruta del repo.
- `ExecStart=$HOME/.blood/bin/blood run -- run`.
- `NERIVIA_DATA` (por defecto `~/.local/share/nerivia`) y
  `NERIVIA_VOICE_HELPER` apuntando a `tools/nerivia_voice.py`.
- `Restart=on-failure`, `RestartSec=5`, `WantedBy=default.target`.

Para quitar el servicio:

```sh
./scripts/install-service.sh --uninstall
```

Variables útiles para instalar en otra ruta o probar sin tocar systemd:

```sh
NERIVIA_DATA=/ruta/datos ./scripts/install-service.sh
NERIVIA_SYSTEMD_DIR=/tmp/prueba ./scripts/install-service.sh   # no llama a systemctl
```

## Límites actuales

- El servicio ejecuta el bucle de voz existente; si no hay micrófono o sesión
  de audio, puede fallar y reiniciarse. No se probó con `systemctl --user` real
  en este entorno.
- No existe aún un subcomando `nerivia daemon` separado ni logs en archivo:
  se usa `journald`.
- El CI no ejecuta las pruebas Python del helper de voz (requieren venv y
  modelos descargados); solo valida el núcleo Blood.
- La unidad no incluye `loginctl enable-linger`: sin sesión gráfica el servicio
  de usuario puede detenerse al cerrar sesión.
