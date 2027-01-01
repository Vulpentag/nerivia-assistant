#!/usr/bin/env python3
"""Graba frases con voz real para calibrar el wake de Nerivia.

Graba 20 llamadas de activación y 20 frases parecidas que NO deben activar,
primero en silencio y luego con música (o solo la condición que se pida).
Los WAV y sus metadatos quedan en local, fuera del repo, para comparar
gramáticas y umbrales con los mismos audios.

Uso:
  python3 tools/record_voice.py --list
  python3 tools/record_voice.py --conditions silencio
  python3 tools/record_voice.py --conditions silencio,musica --music-file ~/Música/tema.wav
  python3 tools/record_voice.py --conditions musica        # música puesta a mano
  python3 tools/record_voice.py --dry-run

Cada caso: Enter para grabar, «s» para saltar, «q» para salir.
No usa red, no sube nada y no borra grabaciones anteriores salvo --overwrite.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import threading
import time
import wave
from datetime import datetime, timezone
from pathlib import Path

SAMPLE_RATE = 16000
CHANNELS = 1
SAMPLE_WIDTH = 2
DEFAULT_OUT = Path.home() / ".local/share/nerivia/voice-recordings"
DEFAULT_SECONDS = 3.0

# 20 llamadas: reparto aproximado entre las tres frases de wake.
WAKE_PHRASES = ["Oye Neri"] * 7 + ["Hola Neri"] * 7 + ["Hey Neri"] * 6

# 20 frases parecidas que no deberían activar (compiten con el wake).
DISTRACTORS = [
    "Oye, nada",
    "Oye, nada de eso",
    "Oye, clara",
    "Oye, cara",
    "Oye, mara",
    "Oye, nariz",
    "Oye, naranja",
    "Oye, mañana",
    "Hola, nada",
    "Hey, nada",
    "Hola, clara",
    "Hey, clara",
    "Hola, María",
    "Oye, abre el navegador",
    "Hola, abre Firefox",
    "Eres muy listo",
    "Nerivia",
    "Nerivia, abre Firefox",
    "Oye, narra",
    "Hola, Sara",
]


def build_cases(only: str, limit: int | None) -> list[dict[str, str]]:
    """Devuelve los casos en orden, opcionalmente filtrados por categoría."""
    cases: list[dict[str, str]] = []
    if only in ("todo", "wake"):
        wake = [{"id": f"wake_{i:02d}", "category": "wake", "text": t}
                for i, t in enumerate(WAKE_PHRASES, 1)]
        cases.extend(wake[:limit] if limit else wake)
    if only in ("todo", "parecidas"):
        dist = [{"id": f"parecida_{i:02d}", "category": "parecidas", "text": t}
                for i, t in enumerate(DISTRACTORS, 1)]
        cases.extend(dist[:limit] if limit else dist)
    return cases


def parse_conditions(value: str) -> list[str]:
    out: list[str] = []
    for part in value.split(","):
        name = part.strip().lower()
        if not name:
            continue
        if name not in ("silencio", "musica"):
            raise argparse.ArgumentTypeError(
                f"condición desconocida {name!r}; usar silencio y/o musica")
        if name not in out:
            out.append(name)
    if not out:
        raise argparse.ArgumentTypeError("indica al menos una condición")
    return out


def load_metadata(path: Path) -> dict[tuple[str, str], dict]:
    entries: dict[tuple[str, str], dict] = {}
    if not path.exists():
        return entries
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        entries[(item.get("condition", ""), item.get("id", ""))] = item
    return entries


def save_metadata(path: Path, entries: dict[tuple[str, str], dict]) -> None:
    tmp = path.with_suffix(".tmp")
    lines = [json.dumps(entries[k], ensure_ascii=False)
             for k in sorted(entries, key=lambda k: (k[0], k[1]))]
    tmp.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    tmp.replace(path)


class MusicLoop:
    """Reproduce un archivo en bucle con pw-play mientras dura la condición."""

    def __init__(self, music_file: Path) -> None:
        self.music_file = music_file
        self._stop = threading.Event()
        self._proc: subprocess.Popen | None = None
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                proc = subprocess.Popen(
                    ["pw-play", str(self.music_file)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except FileNotFoundError:
                print("error: no se encontró pw-play", file=sys.stderr)
                return
            with self._lock:
                self._proc = proc
            while proc.poll() is None:
                if self._stop.is_set():
                    self._terminate(proc)
                    with self._lock:
                        self._proc = None
                    return
                time.sleep(0.1)
            with self._lock:
                self._proc = None

    @staticmethod
    def _terminate(proc: subprocess.Popen) -> None:
        if proc.poll() is not None:
            return
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

    def stop(self) -> None:
        self._stop.set()
        with self._lock:
            proc = self._proc
        if proc is not None:
            self._terminate(proc)
        if self._thread is not None:
            self._thread.join(timeout=2)


def record_wav(path: Path, seconds: float, target: str | None) -> tuple[int, int]:
    """Graba con pw-record y devuelve (frames, bytes). Valida el WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    samples = max(1, int(round(seconds * SAMPLE_RATE)))
    cmd = [
        "pw-record",
        "--rate", str(SAMPLE_RATE),
        "--channels", str(CHANNELS),
        "--format", "s16",
        "--sample-count", str(samples),
    ]
    if target:
        cmd.extend(["--target", target])
    cmd.append(str(path))
    try:
        proc = subprocess.run(cmd, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE, text=True,
                              timeout=seconds + 10)
    except FileNotFoundError as exc:
        raise RuntimeError("no se encontró pw-record (¿PipeWire está activo?)") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"pw-record no terminó en {seconds + 10:.0f} s") from exc

    if not path.exists() or path.stat().st_size < 44:
        detail = (proc.stderr or "").strip().splitlines()
        extra = f": {detail[-1]}" if detail else ""
        raise RuntimeError(f"pw-record no escribió audio (código {proc.returncode}){extra}")

    try:
        with wave.open(str(path), "rb") as w:
            frames = w.getnframes()
            rate = w.getframerate()
            channels = w.getnchannels()
            width = w.getsampwidth()
    except wave.Error as exc:
        raise RuntimeError(f"el WAV grabado no es válido: {exc}") from exc

    # pw-record devuelve 1 al cortar por --sample-count en este equipo aunque el
    # WAV sea correcto; por eso se valida el contenido, no solo el código.
    if frames < max(1, int(samples * 0.5)) or (rate, channels, width) != (
            SAMPLE_RATE, CHANNELS, SAMPLE_WIDTH):
        raise RuntimeError(
            f"WAV inesperado: {frames} frames, {rate} Hz, {channels} canales, "
            f"{width * 8} bits")

    return frames, path.stat().st_size


def print_cases(cases: list[dict[str, str]]) -> None:
    for c in cases:
        print(f"{c['id']:12} [{c['category']:9}] {c['text']}")
    print(f"Total: {len(cases)} casos "
          f"({sum(c['category'] == 'wake' for c in cases)} wake, "
          f"{sum(c['category'] == 'parecidas' for c in cases)} parecidas)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Graba voz real para probar el wake de Nerivia (local, sin red).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("Uso:", 1)[1] if "Uso:" in __doc__ else None,
    )
    parser.add_argument("--conditions", type=parse_conditions,
                        default=parse_conditions("silencio,musica"),
                        help="silencio, musica o silencio,musica (defecto: ambas)")
    parser.add_argument("--only", choices=("todo", "wake", "parecidas"),
                        default="todo", help="qué categoría grabar")
    parser.add_argument("--limit", type=int, default=None,
                        help="máximo de casos por categoría (para pruebas)")
    parser.add_argument("--seconds", type=float, default=DEFAULT_SECONDS,
                        help=f"duración de cada grabación (defecto: {DEFAULT_SECONDS} s)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT,
                        help=f"carpeta de salida (defecto: {DEFAULT_OUT})")
    parser.add_argument("--music-file", type=Path, default=None,
                        help="archivo que pw-play reproduce en bucle para la condición musica")
    parser.add_argument("--manual-music", action="store_true",
                        help="no reproducir música con pw-play; la pones tú")
    parser.add_argument("--target", default=None,
                        help="nombre o serial del nodo PipeWire para pw-record")
    parser.add_argument("--overwrite", action="store_true",
                        help="volver a grabar archivos que ya existen")
    parser.add_argument("--list", action="store_true",
                        help="listar los casos y salir")
    parser.add_argument("--dry-run", action="store_true",
                        help="mostrar el plan sin grabar ni comprobar el micrófono")
    args = parser.parse_args(argv)

    if args.seconds < 0.3 or args.seconds > 20:
        parser.error("--seconds debe estar entre 0.3 y 20")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit debe ser >= 1")
    if args.music_file is not None:
        args.music_file = args.music_file.expanduser()
        if not args.music_file.is_file():
            parser.error(f"no existe --music-file: {args.music_file}")
    if args.manual_music and args.music_file:
        parser.error("usa --music-file o --manual-music, no ambos")

    cases = build_cases(args.only, args.limit)
    if not cases:
        parser.error("no hay casos para grabar")
    out_dir = args.out.expanduser()

    if args.list:
        print_cases(cases)
        return 0

    if args.dry_run:
        print(f"Salida: {out_dir}")
        print(f"Condiciones: {', '.join(args.conditions)}; "
              f"{args.seconds:.1f} s por caso; {len(cases)} casos por condición")
        if "musica" in args.conditions:
            source = (str(args.music_file) if args.music_file
                      else "manual (tú pones la música)" if args.manual_music
                      else "manual (no hay --music-file)")
            print(f"Música: {source}")
        print_cases(cases)
        return 0

    if shutil.which("pw-record") is None:
        print("error: no se encontró pw-record", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = out_dir / "metadata.jsonl"
    metadata = load_metadata(metadata_path)
    recorded = 0
    skipped = 0

    print(f"Salida: {out_dir}")
    print(f"Formato: {SAMPLE_RATE} Hz, {CHANNELS} canal, s16; "
          f"{args.seconds:.1f} s por caso")
    print("Enter = grabar · s = saltar · q = salir\n")

    try:
        for condition in args.conditions:
            music: MusicLoop | None = None
            print(f"=== Condición: {condition} ===")
            if condition == "musica":
                if args.music_file and not args.manual_music:
                    music = MusicLoop(args.music_file)
                    music.start()
                    print(f"Reproduciendo en bucle: {args.music_file}")
                else:
                    print("Pon la música que quieras usar (mismo volumen y equipo "
                          "que en el uso real).")
                    try:
                        input("Pulsa Enter cuando ya esté sonando... ")
                    except EOFError:
                        print("\nCancelado.")
                        return 1
                print("Mantén la música sonando durante toda la condición.\n")
            else:
                print("Grabando en silencio: sin música ni vídeo de fondo.\n")

            for case in cases:
                rel = Path(condition) / case["category"] / f"{case['id']}.wav"
                dest = out_dir / rel
                if dest.exists() and not args.overwrite:
                    print(f"[{condition}] {case['id']}: ya existe, se salta")
                    skipped += 1
                    continue
                try:
                    answer = input(
                        f"[{condition}] {case['id']} ({case['category']}): "
                        f"«{case['text']}»\n  Enter para grabar, s saltar, q salir: "
                    ).strip().lower()
                except EOFError:
                    print("\nFin de la entrada; se detiene.")
                    raise SystemExit(0)
                if answer == "q":
                    raise SystemExit(0)
                if answer == "s":
                    skipped += 1
                    continue
                if answer not in ("", "g"):
                    print("  respuesta no reconocida; se salta.")
                    skipped += 1
                    continue

                print(f"  grabando {args.seconds:.1f} s...", flush=True)
                try:
                    frames, size = record_wav(dest, args.seconds, args.target)
                except RuntimeError as exc:
                    print(f"  error: {exc}", file=sys.stderr)
                    return 1
                recorded += 1
                metadata[(condition, case["id"])] = {
                    "id": case["id"],
                    "condition": condition,
                    "category": case["category"],
                    "text": case["text"],
                    "file": str(rel),
                    "sample_rate": SAMPLE_RATE,
                    "channels": CHANNELS,
                    "bits": SAMPLE_WIDTH * 8,
                    "seconds": args.seconds,
                    "frames": frames,
                    "bytes": size,
                    "music": (args.music_file.name if args.music_file and not args.manual_music
                              else "manual" if condition == "musica" else None),
                    "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                }
                save_metadata(metadata_path, metadata)
                print(f"  ok: {frames} frames ({size} bytes) -> {dest}")
            if music is not None:
                music.stop()
            print()
    except (KeyboardInterrupt, SystemExit):
        print("\nInterrumpido; las grabaciones ya guardadas quedan en disco.")
    finally:
        # Por si se sale a mitad de la condición de música.
        for _name, obj in list(locals().items()):
            if isinstance(obj, MusicLoop):
                obj.stop()

    print(f"Listo: {recorded} grabadas, {skipped} saltadas.")
    print(f"Metadatos: {metadata_path}")
    print("Para borrar todo: rm -rf " + str(out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
