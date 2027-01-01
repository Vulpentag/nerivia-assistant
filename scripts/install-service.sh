#!/bin/sh
# Instala o quita la unidad de usuario systemd de Nerivia.
# Uso:
#   ./scripts/install-service.sh          # escribe ~/.config/systemd/user/nerivia.service
#   ./scripts/install-service.sh --now    # ademas habilita e inicia el servicio
#   ./scripts/install-service.sh --uninstall
# Requiere systemd de usuario y el entorno de ./scripts/setup-tools.sh.
# No usa sudo ni root.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
ACTION=${1:-install}
DATA=${NERIVIA_DATA:-"$HOME/.local/share/nerivia"}
BLOOD=${BLOOD_BIN:-"$HOME/.blood/bin/blood"}
UNIT_DIR=${NERIVIA_SYSTEMD_DIR:-"$HOME/.config/systemd/user"}
UNIT="$UNIT_DIR/nerivia.service"
USE_SYSTEMCTL=1
if [ -n "${NERIVIA_SYSTEMD_DIR:-}" ]; then
    USE_SYSTEMCTL=0
fi

if [ "$ACTION" = "--uninstall" ]; then
    if [ "$USE_SYSTEMCTL" = 1 ] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user disable --now nerivia.service 2>/dev/null || true
    fi
    rm -f "$UNIT"
    if [ "$USE_SYSTEMCTL" = 1 ] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user daemon-reload 2>/dev/null || true
    fi
    printf 'Servicio Nerivia quitado de %s\n' "$UNIT"
    exit 0
fi

if [ ! -x "$BLOOD" ]; then
    printf 'error: no existe %s; ejecuta ./scripts/setup-tools.sh primero\n' "$BLOOD" >&2
    exit 1
fi

mkdir -p "$UNIT_DIR"
cat > "$UNIT" <<UNIT_EOF
[Unit]
Description=Nerivia - asistente de voz local (prototipo)
Documentation=https://github.com/Vulpentag/nerivia-assistant
After=pipewire.service wireplumber.service
Wants=pipewire.service

[Service]
Type=simple
WorkingDirectory=$ROOT
Environment=NERIVIA_DATA=$DATA
Environment=NERIVIA_VOICE_HELPER=$ROOT/tools/nerivia_voice.py
Environment=PYTHONUNBUFFERED=1
ExecStart=$BLOOD run -- run
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
UNIT_EOF

if [ "$USE_SYSTEMCTL" = 1 ] && command -v systemctl >/dev/null 2>&1; then
    systemctl --user daemon-reload
fi
printf 'Unidad escrita en %s\n' "$UNIT"
if [ "$ACTION" = "--now" ]; then
    if [ "$USE_SYSTEMCTL" = 1 ] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user enable --now nerivia.service
        printf 'Servicio habilitado e iniciado. Logs: journalctl --user -u nerivia.service -f\n'
    else
        printf 'systemctl no disponible en este entorno; la unidad quedo escrita.\n'
    fi
else
    printf 'Para habilitarlo e iniciarlo:\n  systemctl --user daemon-reload\n  systemctl --user enable --now nerivia.service\n  journalctl --user -u nerivia.service -f\n'
fi
