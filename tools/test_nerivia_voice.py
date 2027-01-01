#!/usr/bin/env python3
"""Pruebas sin micrófono del helper de voz de Nerivia.

Se ejecutan con el venv principal:
  "$HOME/.local/share/nerivia/venv/bin/python" tools/test_nerivia_voice.py
"""
from __future__ import annotations

import json
import os
import tempfile
import wave
from pathlib import Path

import numpy as np

import nerivia_voice as nv


def test_normalizacion_y_candidatos() -> None:
    assert nv.normalize_text("¡Oye, Neri!") == "oye neri"
    assert nv.normalize_text("  HOLA   NERI  ") == "hola neri"
    assert nv.normalize_text("Oye, mañana") == "oye manana"
    for text in ("Oye Neri", "hola, neri", "Hey Neri.", "Oye Neri, abre Firefox"):
        assert nv.is_wake_candidate(text), text
    for text in ("Nerivia", "Oye nada", "Oye, clara", "Hola María",
                 "Eres muy listo", "Oye, abre el navegador", ""):
        assert not nv.is_wake_candidate(text), text


def test_gramatica_de_vosk() -> None:
    grammar = json.loads(nv.build_wake_grammar())
    assert isinstance(grammar, list)
    for phrase in nv.WAKE_PHRASES:
        assert phrase in grammar, phrase
    assert "[unk]" in grammar
    assert "oye nada" not in grammar  # «nada» hacía que Vosk perdiera «neri»
    assert "oye clara" in grammar
    assert "hola clara" in grammar
    assert "neri" not in grammar  # una sola palabra no despierta
    assert len(grammar) == len(set(grammar))
    assert json.loads(nv.build_wake_grammar()) == grammar


def test_wav_a_16k() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "ocho.wav"
        rate = 8000
        samples = np.arange(rate, dtype="<i2") % 1000
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(samples.tobytes())
        pcm = nv.read_wav_16k(path)
        assert len(pcm) == 16000, len(pcm)
        assert pcm.dtype == np.int16


def test_deteccion_de_saturacion_inicial() -> None:
    assert not nv.is_settled_piece(b"\xff\x7f" * 1600)  # +1.0 saturado
    assert not nv.is_settled_piece(b"\x00\x80" * 1600)  # -1.0 saturado
    assert not nv.is_settled_piece(b"\x00\x40" * 1600)  # continua +0.5
    assert nv.is_settled_piece(b"\x00\x00" * 1600)  # silencio
    quiet = (np.sin(np.arange(1600) * 0.1) * 1000).astype("<i2")
    assert nv.is_settled_piece(quiet.tobytes())


def test_hablar_sin_reproducir() -> None:
    model = nv.voice_model_path()
    if not model.is_file():
        print("  (se salta síntesis: falta el modelo de voz)")
        return
    before = {p.name for p in Path(tempfile.gettempdir()).glob("nerivia-tts-*")}
    nv.speak_text("Hola, soy Nerivia.", play=False)
    after = {p.name for p in Path(tempfile.gettempdir()).glob("nerivia-tts-*")}
    assert after <= before, "quedó un WAV temporal de TTS"


def main() -> int:
    test_normalizacion_y_candidatos()
    print("OK normalización y candidatos")
    test_gramatica_de_vosk()
    print("OK gramática Vosk")
    test_wav_a_16k()
    print("OK WAV a 16 kHz")
    test_deteccion_de_saturacion_inicial()
    print("OK saturación inicial")
    test_hablar_sin_reproducir()
    print("OK TTS sin reproducir")
    print("OK voz")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
