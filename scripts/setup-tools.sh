#!/bin/sh
# Instala las herramientas de Nerivia sin sudo, en el home del usuario.
# Uso: ./scripts/setup-tools.sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
DATA=${NERIVIA_DATA:-"$HOME/.local/share/nerivia"}
export NERIVIA_DATA="$DATA"
LOCAL_BIN="$HOME/.local/bin"
BLOOD_BIN="$HOME/.blood/bin"

say() { printf '==> %s\n' "$*"; }

# 1. Blood
if [ ! -x "$BLOOD_BIN/blood" ]; then
    say "Instalando Blood en ~/.blood"
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    curl -fsSL https://blood-lang.org/install.sh -o "$tmp/install.sh"
    sh "$tmp/install.sh"
else
    say "Blood ya esta en $BLOOD_BIN/blood"
fi

# 2. uv
if [ ! -x "$LOCAL_BIN/uv" ]; then
    say "Instalando uv en ~/.local/bin"
    tmp=$(mktemp -d)
    curl -fsSL https://astral.sh/uv/install.sh -o "$tmp/uv-install.sh"
    INSTALLER_NO_MODIFY_PATH=1 sh "$tmp/uv-install.sh"
    rm -rf "$tmp"
else
    say "uv ya esta en $LOCAL_BIN/uv"
fi

export PATH="$LOCAL_BIN:$BLOOD_BIN:$PATH"
blood --version
uv --version

# 3. Python 3.12 + dependencias
say "Preparando Python 3.12 y el entorno en $DATA/venv"
mkdir -p "$DATA/models"
uv python install 3.12
if [ ! -x "$DATA/venv/bin/python" ]; then
    uv venv --python 3.12 "$DATA/venv"
fi
uv pip install --python "$DATA/venv/bin/python" -r "$ROOT/tools/requirements.txt"

PY="$DATA/venv/bin/python"

# 4. Voces de Piper
if [ ! -f "$DATA/models/piper/es_ES-davefx-medium.onnx" ]; then
    say "Descargando voces de Piper"
    mkdir -p "$DATA/models/piper"
    "$PY" -m piper.download_voices --download-dir "$DATA/models/piper" \
        es_ES-davefx-medium es_ES-sharvard-medium
else
    say "Voces de Piper ya descargadas"
fi

# 5. Modelo de Vosk para la palabra clave
if [ ! -d "$DATA/models/vosk-model-small-es-0.42" ]; then
    say "Descargando Vosk espanol pequeno (38 MB)"
    curl -fL --retry 3 -o "$DATA/vosk-es-small.zip" \
        https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip
    unzip -q -o "$DATA/vosk-es-small.zip" -d "$DATA/models"
    rm -f "$DATA/vosk-es-small.zip"
else
    say "Modelo de Vosk ya descargado"
fi

# 6. Modelos de Whisper (tiny y base; small no compensa en CPU de 2 nucleos)
if [ ! -d "$DATA/models/whisper/models--Systran--faster-whisper-base" ] || \
   [ ! -d "$DATA/models/whisper/models--Systran--faster-whisper-tiny" ]; then
    say "Descargando modelos de Whisper (tiny y base)"
    "$PY" - <<PY
import os
from faster_whisper import WhisperModel
root = os.path.join(os.environ["NERIVIA_DATA"], "models", "whisper")
for name in ("tiny", "base"):
    WhisperModel(name, device="cpu", compute_type="int8", cpu_threads=4, download_root=root)
    print("listo:", name)
PY
else
    say "Modelos de Whisper ya descargados"
fi

say "Listo."
say "Anade al PATH si no lo tienes: export PATH=\"\$HOME/.local/bin:\$HOME/.blood/bin:\$PATH\""
