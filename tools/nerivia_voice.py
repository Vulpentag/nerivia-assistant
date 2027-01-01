#!/usr/bin/env python3
"""Helper de voz de Nerivia: audio local, sin red y sin decidir respuestas.

Escucha con pw-record, propone candidatos de wake con Vosk, los verifica con
faster-whisper y envía eventos JSONL al núcleo Blood por stdout. Recibe por
stdin órdenes JSONL del núcleo (`say`, `quit`) y habla con Piper + pw-play.

El helper no elige frases ni acciones: si el texto verificado es de verdad el
wake lo decide el núcleo Blood (`nerivia.wake` / `nerivia.voz`).

Uso:
  python tools/nerivia_voice.py listen [--verify-model tiny] [--target MIC]
  python tools/nerivia_voice.py listen --input-wav prueba.wav --no-play
  python tools/nerivia_voice.py speak "Hola"
  python tools/nerivia_voice.py mic-check --seconds 3
  python tools/nerivia_voice.py diagnose --seconds 6
"""
from __future__ import annotations

import argparse
import json
import math
import os
import queue
import select
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import wave
from collections import deque
from pathlib import Path

SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_BYTES = 3200  # 100 ms de PCM s16 mono a 16 kHz
BUFFER_SECONDS = 2.4
# Al abrir algunos micrófonos (p. ej. audífonos con cable) el ADC satura
# durante unos segundos. Se descartan los bloques iniciales saturados antes de
# alimentar a Vosk para que la frase no se pierda entre basura.
SETTLE_MAX_SECONDS = 8.0
SETTLE_MAX_CLIP_FRACTION = 0.02
SETTLE_MAX_ABS_MEAN = 0.08
SETTLE_MAX_RMS = 0.25
# Tras hablar, se descarta el audio del micrófono durante un breve margen para
# no despertar de nuevo con la propia voz o su eco en los audífonos.
POST_SPEECH_SUPPRESS_SECONDS = 0.8

WAKE_PHRASES = ("oye neri", "hola neri", "hey neri")
PREFIXES = ("oye", "hola", "hey")
# Competidores para que la gramática cerrada de Vosk no convierta cualquier
# «oye ...» en «oye neri». No incluir «nada»: con voz real el modelo pequeño
# confundía «neri» con «nada» y se perdían las llamadas. Aun así hace falta la
# verificación de Whisper sobre el audio reciente.
COMPETITOR_WORDS = (
    "clara", "cara", "mara", "narra", "nariz", "naranja",
    "manana", "sara", "maria",
)
DEFAULT_VOICE = "es_ES-sharvard-medium.onnx"


def data_dir() -> Path:
    return Path(os.environ.get("NERIVIA_DATA", "~/.local/share/nerivia")).expanduser()


def normalize_text(text: str) -> str:
    """Minúsculas, sin acentos ni signos, palabras separadas por un espacio."""
    folded = unicodedata.normalize("NFD", text.lower())
    folded = "".join(c for c in folded if unicodedata.category(c) != "Mn")
    out: list[str] = []
    current: list[str] = []
    for c in folded:
        if c.isascii() and c.isalnum():
            current.append(c)
        else:
            if current:
                out.append("".join(current))
                current = []
    if current:
        out.append("".join(current))
    return " ".join(out)


def is_wake_candidate(text: str) -> bool:
    """True si la frase normalizada contiene un wake como palabras seguidas."""
    words = normalize_text(text).split()
    for i in range(len(words) - 1):
        if words[i] in PREFIXES and words[i + 1] == "neri":
            return True
    return False


def build_wake_grammar() -> str:
    phrases = list(WAKE_PHRASES)
    for prefix in PREFIXES:
        for word in COMPETITOR_WORDS:
            phrase = f"{prefix} {word}"
            if phrase not in phrases:
                phrases.append(phrase)
    phrases.append("[unk]")
    return json.dumps(phrases, ensure_ascii=False)


def audio_piece_stats(data: bytes) -> tuple[float, float, float]:
    """Devuelve (rms, fracción saturada, media) de un bloque PCM s16."""
    import numpy as np

    if len(data) < 2:
        return 0.0, 0.0, 0.0
    usable = len(data) - (len(data) % 2)
    pcm = np.frombuffer(data[:usable], dtype="<i2").astype(np.float32) / 32768.0
    if len(pcm) == 0:
        return 0.0, 0.0, 0.0
    rms = float(np.sqrt(np.mean(pcm * pcm)))
    clipped = float(np.mean((pcm >= 0.999) | (pcm <= -0.999)))
    return rms, clipped, float(np.mean(pcm))


def is_settled_piece(data: bytes) -> bool:
    """True si el bloque no está saturado ni desplazado por continua."""
    rms, clipped, mean = audio_piece_stats(data)
    return (clipped <= SETTLE_MAX_CLIP_FRACTION
            and abs(mean) <= SETTLE_MAX_ABS_MEAN
            and rms <= SETTLE_MAX_RMS)


def emit_event(event: str, *, text: str = "", vosk: str = "",
               confidence: float = 0.0, message: str = "") -> None:
    """Escribe una línea JSONL al núcleo. Todas las claves van siempre."""
    payload = {
        "event": event,
        "text": text,
        "vosk": vosk,
        "confidence": round(float(confidence), 4),
        "message": message,
    }
    print(json.dumps(payload, ensure_ascii=False), flush=True)


class StdinReader(threading.Thread):
    """Lee órdenes JSONL del núcleo sin bloquear el bucle de audio."""

    def __init__(self, commands: "queue.Queue[dict]") -> None:
        super().__init__(daemon=True)
        self.commands = commands

    def run(self) -> None:
        try:
            for raw in sys.stdin:
                line = raw.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError as exc:
                    print(f"orden JSON inválida: {exc}", file=sys.stderr, flush=True)
                    continue
                if isinstance(msg, dict):
                    self.commands.put(msg)
        except (OSError, ValueError):
            pass
        finally:
            self.commands.put({"cmd": "eof"})


class Capture:
    """Captura PCM s16 mono a 16 kHz desde pw-record por stdout."""

    def __init__(self, target: str | None = None) -> None:
        self.target = target
        self.proc: subprocess.Popen | None = None
        self.fd: int | None = None

    def start(self) -> None:
        if shutil.which("pw-record") is None:
            raise RuntimeError("no se encontró pw-record (¿PipeWire está activo?)")
        cmd = [
            "pw-record", "-a", "--rate", str(SAMPLE_RATE),
            "--channels", str(CHANNELS), "--format", "s16",
        ]
        if self.target:
            cmd.extend(["--target", self.target])
        cmd.append("-")
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        assert self.proc.stdout is not None
        self.fd = self.proc.stdout.fileno()

    def read(self, timeout: float = 0.05) -> tuple[bytes, bool]:
        """Devuelve (bytes, viva). `viva=False` si pw-record terminó."""
        if self.proc is None or self.fd is None:
            return b"", False
        if self.proc.poll() is not None:
            return b"", False
        ready, _, _ = select.select([self.fd], [], [], timeout)
        if not ready:
            return b"", True
        try:
            data = os.read(self.fd, 6400)
        except BlockingIOError:
            return b"", True
        if not data:
            return b"", False
        return data, True

    def drain(self) -> None:
        if self.proc is None or self.fd is None:
            return
        while self.proc.poll() is None:
            ready, _, _ = select.select([self.fd], [], [], 0)
            if not ready:
                break
            try:
                data = os.read(self.fd, 65536)
            except BlockingIOError:
                break
            if not data:
                break

    def stop(self) -> None:
        proc = self.proc
        self.proc = None
        self.fd = None
        if proc is None:
            return
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        if proc.stdout is not None:
            proc.stdout.close()


def piper_bin() -> str:
    candidate = Path(sys.executable).with_name("piper")
    if candidate.is_file() and os.access(candidate, os.X_OK):
        return str(candidate)
    found = shutil.which("piper")
    if found:
        return found
    raise RuntimeError("no se encontró piper (¿ejecutas el venv de Nerivia?)")


def voice_model_path(voice: str | None = None) -> Path:
    models = data_dir() / "models" / "piper"
    if voice:
        p = Path(voice).expanduser()
        if p.is_file():
            return p
        p = models / voice
        if not p.suffix:
            p = p.with_suffix(".onnx")
        return p
    env_voice = os.environ.get("NERIVIA_VOICE")
    if env_voice:
        return voice_model_path(env_voice)
    return models / DEFAULT_VOICE


def synthesize(text: str, voice_model: Path, wav_path: Path) -> None:
    """Sintetiza `text` a un WAV temporal con Piper (sin red)."""
    if not voice_model.is_file():
        raise RuntimeError(f"falta el modelo de voz: {voice_model}")
    cmd = [piper_bin(), "-m", str(voice_model), "-f", str(wav_path)]
    try:
        proc = subprocess.run(
            cmd, input=(text + "\n").encode("utf-8"),
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=30,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("no se encontró piper") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("piper tardó demasiado") from exc
    if proc.returncode != 0 or not wav_path.is_file() or wav_path.stat().st_size < 44:
        detail = proc.stderr.decode("utf-8", errors="replace").strip().splitlines()
        extra = f": {detail[-1]}" if detail else ""
        raise RuntimeError(f"piper falló (código {proc.returncode}){extra}")


def play_wav(wav_path: Path) -> None:
    if shutil.which("pw-play") is None:
        raise RuntimeError("no se encontró pw-play (¿PipeWire está activo?)")
    try:
        proc = subprocess.run(
            ["pw-play", str(wav_path)],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=60,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("pw-play tardó demasiado") from exc
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace").strip().splitlines()
        extra = f": {detail[-1]}" if detail else ""
        raise RuntimeError(f"pw-play falló (código {proc.returncode}){extra}")


def speak_text(text: str, voice: str | None = None, play: bool = True) -> None:
    """Sintetiza y reproduce una frase; el WAV temporal se borra siempre."""
    text = text.strip()
    if not text:
        return
    model = voice_model_path(voice)
    fd, tmp = tempfile.mkstemp(prefix="nerivia-tts-", suffix=".wav")
    os.close(fd)
    wav_path = Path(tmp)
    try:
        synthesize(text, model, wav_path)
        if play:
            play_wav(wav_path)
    finally:
        try:
            wav_path.unlink()
        except FileNotFoundError:
            pass


def read_wav_16k(path: Path):
    """Lee un WAV PCM s16 mono y lo devuelve como int16 a 16 kHz."""
    import numpy as np

    with wave.open(str(path), "rb") as w:
        channels = w.getnchannels()
        width = w.getsampwidth()
        rate = w.getframerate()
        frames = w.getnframes()
        raw = w.readframes(frames)
    if width != 2:
        raise RuntimeError(f"WAV no soportado: {width * 8} bits (se esperaba s16)")
    if channels < 1:
        raise RuntimeError("WAV sin canales")
    pcm = np.frombuffer(raw, dtype="<i2")
    if channels > 1:
        pcm = pcm.reshape(-1, channels)[:, 0]
    if rate != SAMPLE_RATE:
        if len(pcm) == 0:
            return pcm
        duration = len(pcm) / float(rate)
        target_n = max(1, int(round(duration * SAMPLE_RATE)))
        x_old = np.linspace(0.0, 1.0, num=len(pcm), endpoint=False)
        x_new = np.linspace(0.0, 1.0, num=target_n, endpoint=False)
        pcm = np.interp(x_new, x_old, pcm.astype(np.float32)).astype(np.int16)
    return pcm.astype(np.int16, copy=False)


def whisper_transcribe(model, audio) -> tuple[str, float]:
    """Transcribe una ventana int16 con faster-whisper; devuelve texto y confianza heurística."""
    import numpy as np

    samples = audio.astype(np.float32) / 32768.0
    segments, _info = model.transcribe(
        samples,
        language="es",
        beam_size=1,
        best_of=1,
        condition_on_previous_text=False,
        initial_prompt="Órdenes para Nerivia: oye Neri, hola Neri, hey Neri.",
        hotwords="Neri",
        vad_filter=False,
    )
    texts: list[str] = []
    weighted = 0.0
    weight_sum = 0.0
    for seg in segments:
        piece = seg.text.strip()
        if piece:
            texts.append(piece)
        duration = max(0.1, float(seg.end - seg.start))
        avg_logprob = max(-5.0, min(0.0, float(getattr(seg, "avg_logprob", -5.0))))
        weighted += avg_logprob * duration
        weight_sum += duration
    text = " ".join(texts).strip()
    confidence = math.exp(weighted / weight_sum) if weight_sum > 0 else 0.0
    return text, confidence


def vosk_transcribe(model, pcm, grammar: str | None = None) -> list[str]:
    """Transcribe un array int16 con Vosk; devuelve las frases cerradas y la final."""
    from vosk import KaldiRecognizer  # type: ignore

    text = pcm.astype("<i2").tobytes()
    if grammar is None:
        recognizer = KaldiRecognizer(model, SAMPLE_RATE)
    else:
        recognizer = KaldiRecognizer(model, SAMPLE_RATE, grammar)
    phrases: list[str] = []
    for i in range(0, len(text), CHUNK_BYTES):
        if recognizer.AcceptWaveform(text[i:i + CHUNK_BYTES]):
            try:
                result = json.loads(recognizer.Result())
            except (json.JSONDecodeError, TypeError):
                continue
            piece = str(result.get("text", "")).strip()
            if piece:
                phrases.append(piece)
    try:
        result = json.loads(recognizer.FinalResult())
    except (json.JSONDecodeError, TypeError):
        result = {}
    piece = str(result.get("text", "")).strip()
    if piece:
        phrases.append(piece)
    return phrases


class Listener:
    """Escucha, propone candidatos Vosk y verifica con Whisper."""

    def __init__(self, *, verify_model: str = "tiny", voice: str | None = None,
                 target: str | None = None, input_wav: Path | None = None,
                 play: bool = True, buffer_seconds: float = BUFFER_SECONDS,
                 debug: bool = False) -> None:
        self.verify_model_name = verify_model
        self.voice = voice
        self.target = target
        self.input_wav = input_wav
        self.play = play
        self.debug = debug
        self.max_samples = int(buffer_seconds * SAMPLE_RATE)
        self.buffer: deque = deque()
        self.buffer_samples = 0
        self.pcm_tail = b""
        self.suppress_until = 0.0
        self.capture = Capture(target)
        self.vosk_model = None
        self.recognizer = None
        self.whisper = None
        self.grammar = build_wake_grammar()

    def load(self) -> None:
        models = data_dir() / "models"
        vosk_dir = models / "vosk-model-small-es-0.42"
        whisper_dir = models / "whisper"
        if not vosk_dir.is_dir():
            raise RuntimeError(f"falta el modelo Vosk: {vosk_dir}")
        from vosk import KaldiRecognizer, Model, SetLogLevel  # type: ignore

        SetLogLevel(-1)
        self.vosk_model = Model(str(vosk_dir))
        self._kaldi_cls = KaldiRecognizer
        self.recognizer = self._new_recognizer()
        try:
            from faster_whisper import WhisperModel  # type: ignore

            self.whisper = WhisperModel(
                self.verify_model_name, device="cpu", compute_type="int8",
                cpu_threads=4, download_root=str(whisper_dir),
                local_files_only=True,
            )
        except Exception as exc:
            raise RuntimeError(
                f"no se pudo cargar Whisper {self.verify_model_name} desde "
                f"{whisper_dir}: {exc}") from exc

    def _new_recognizer(self):
        return self._kaldi_cls(self.vosk_model, SAMPLE_RATE, self.grammar)

    def reset_audio(self) -> None:
        self.recognizer = self._new_recognizer()
        self.buffer.clear()
        self.buffer_samples = 0
        self.pcm_tail = b""

    def feed(self, data: bytes) -> None:
        import numpy as np

        data = self.pcm_tail + data
        if len(data) % 2:
            self.pcm_tail = data[-1:]
            data = data[:-1]
        else:
            self.pcm_tail = b""
        if not data:
            return
        chunk = data
        while chunk:
            piece, chunk = chunk[:CHUNK_BYTES], chunk[CHUNK_BYTES:]
            pcm = np.frombuffer(piece, dtype="<i2")
            if len(pcm) == 0:
                continue
            self.buffer.append(pcm.copy())
            self.buffer_samples += len(pcm)
            while self.buffer_samples > self.max_samples and self.buffer:
                old = self.buffer.popleft()
                self.buffer_samples -= len(old)
            if self.recognizer.AcceptWaveform(piece):
                self._on_endpoint()

    def _recent_audio(self):
        import numpy as np

        if not self.buffer:
            return np.zeros(0, dtype="<i2")
        return np.concatenate(list(self.buffer))

    def _on_endpoint(self) -> None:
        try:
            result = json.loads(self.recognizer.Result())
        except (json.JSONDecodeError, TypeError):
            return
        self._handle_vosk_text(str(result.get("text", "")))

    def _finish_audio(self) -> None:
        try:
            result = json.loads(self.recognizer.FinalResult())
        except (json.JSONDecodeError, TypeError):
            return
        self._handle_vosk_text(str(result.get("text", "")))

    def _debug(self, message: str) -> None:
        if self.debug:
            print(f"[debug] {message}", file=sys.stderr, flush=True)

    def _handle_vosk_text(self, raw_text: str) -> None:
        vosk_text = normalize_text(raw_text)
        candidate = is_wake_candidate(vosk_text)
        self._debug(f"vosk fin='{vosk_text}' candidato={'si' if candidate else 'no'}")
        if not candidate:
            return
        audio = self._recent_audio()
        if len(audio) == 0:
            return
        started = time.monotonic()
        try:
            transcript, confidence = self._verify(audio)
        except Exception as exc:  # noqa: BLE001
            emit_event("error", vosk=vosk_text, message=f"verificación: {exc}")
            return
        elapsed_ms = int(round((time.monotonic() - started) * 1000))
        emit_event(
            "heard", text=transcript, vosk=vosk_text, confidence=confidence,
            message=f"{elapsed_ms} ms",
        )
        if self.capture.proc is not None:
            # Descarta el audio capturado mientras Whisper verificaba y borra
            # el histórico: si no, una verificación posterior podría volver a
            # leer el mismo «oye neri» y responder en bucle.
            self.capture.drain()
            self.reset_audio()

    def _verify(self, audio) -> tuple[str, float]:
        return whisper_transcribe(self.whisper, audio)

    def _handle_command(self, msg: dict) -> bool:
        """Atiende una orden del núcleo. Devuelve False para terminar."""
        cmd = str(msg.get("cmd", "")).strip().lower()
        if cmd in ("quit", "eof"):
            return False
        if cmd == "say":
            text = str(msg.get("text", "")).strip()
            if not text:
                return True
            speak_started = time.monotonic()
            try:
                speak_text(text, self.voice, play=self.play)
                emit_event("spoken", text=text,
                           message="reproducido" if self.play else "sin reproducir")
            except Exception as exc:  # noqa: BLE001
                emit_event("error", text=text, message=f"say: {exc}")
            if self.capture.proc is not None:
                # No alimentar a Vosk con la propia voz ni con audio viejo.
                self.capture.drain()
                self.reset_audio()
                spoke_for = time.monotonic() - speak_started
                suppress = max(POST_SPEECH_SUPPRESS_SECONDS,
                               spoke_for - 1.2 + POST_SPEECH_SUPPRESS_SECONDS)
                self.suppress_until = time.monotonic() + suppress
                self._debug(f"supresión tras hablar: {suppress:.1f} s")
        return True

    def _drain_commands(self, commands: "queue.Queue[dict]") -> tuple[bool, bool]:
        """Procesa órdenes pendientes. Devuelve (seguir, eof_recibido)."""
        keep_going = True
        eof = False
        while True:
            try:
                msg = commands.get_nowait()
            except queue.Empty:
                break
            if str(msg.get("cmd", "")) == "eof":
                eof = True
            if not self._handle_command(msg):
                if str(msg.get("cmd", "")) == "eof":
                    eof = True
                else:
                    keep_going = False
        return keep_going, eof

    def _calibrate_live(self, commands: "queue.Queue[dict]") -> tuple[bool, bytes]:
        """Descarta la saturación inicial del micrófono.

        Devuelve (seguir, bytes_sobrantes). Si el micrófono se estabiliza,
        empieza a alimentar a Vosk justo después de ese punto.
        """
        started = time.monotonic()
        pending = b""
        last_log = started
        while True:
            keep, eof = self._drain_commands(commands)
            if not keep or eof:
                return False, b""
            elapsed = time.monotonic() - started
            if elapsed >= SETTLE_MAX_SECONDS:
                emit_event(
                    "error",
                    message=(
                        f"micrófono saturado tras {elapsed:.1f} s; "
                        "revisa la entrada de PipeWire"))
                self._debug(f"calibración agotada tras {elapsed:.1f} s")
                return True, pending
            data, alive = self.capture.read(0.05)
            if not alive:
                code = self.capture.proc.poll() if self.capture.proc else None
                emit_event("error", message=f"pw-record terminó (código {code})")
                return False, b""
            if not data:
                continue
            pending += data
            while len(pending) >= CHUNK_BYTES:
                piece, pending = pending[:CHUNK_BYTES], pending[CHUNK_BYTES:]
                rms, clipped, mean = audio_piece_stats(piece)
                now = time.monotonic()
                if self.debug and now - last_log >= 0.5:
                    last_log = now
                    self._debug(
                        f"calibrando {elapsed:.1f}s "
                        f"rms={20.0 * math.log10(max(rms, 1e-9)):.1f}dB "
                        f"clip={clipped * 100.0:.0f}% media={mean:+.2f}")
                if is_settled_piece(piece):
                    self._debug(f"micrófono estabilizado en {elapsed:.1f} s")
                    return True, pending

    def run_live(self, commands: "queue.Queue[dict]") -> None:
        self.capture.start()
        self._debug("captura iniciada")
        try:
            keep, pending = self._calibrate_live(commands)
            if not keep:
                return
            emit_event("ready", message=f"verify={self.verify_model_name} source=mic")
            if pending:
                self.feed(pending)
            last_level = time.monotonic()
            debug_audio = b""
            while True:
                keep, eof = self._drain_commands(commands)
                if not keep or eof:
                    break
                data, alive = self.capture.read(0.05)
                if not alive:
                    code = self.capture.proc.poll() if self.capture.proc else None
                    emit_event("error", message=f"pw-record terminó (código {code})")
                    break
                if data:
                    if time.monotonic() < self.suppress_until:
                        # Descarta el audio capturado mientras hablábamos o su
                        # cola inmediata (eco en audífonos, buffering de pipe).
                        continue
                    self.feed(data)
                    if self.debug:
                        debug_audio = (debug_audio + data)[-32000:]
                        now = time.monotonic()
                        if now - last_level >= 1.0:
                            last_level = now
                            rms, clipped, mean = audio_piece_stats(debug_audio)
                            self._debug(
                                f"nivel rms={20.0 * math.log10(max(rms, 1e-9)):.1f}dB "
                                f"clip={clipped * 100.0:.1f}% media={mean:+.2f}")
        finally:
            self.capture.stop()

    def _say_in_wav_mode(self, msg: dict) -> bool:
        return self._handle_command(msg)

    def run_wav(self, commands: "queue.Queue[dict]", linger_ms: int = 1200) -> None:
        pcm = read_wav_16k(self.input_wav)
        if len(pcm) == 0:
            emit_event("error", message="WAV vacío")
            return
        emit_event("ready", message=f"verify={self.verify_model_name} source=wav")
        raw = pcm.astype("<i2").tobytes()
        for i in range(0, len(raw), CHUNK_BYTES):
            keep, _eof = self._drain_commands(commands)
            if not keep:
                return
            self.feed(raw[i:i + CHUNK_BYTES])
        self._finish_audio()
        deadline = time.monotonic() + max(0.0, linger_ms / 1000.0)
        while time.monotonic() < deadline:
            keep, _eof = self._drain_commands(commands)
            if not keep:
                return
            time.sleep(0.02)


def cmd_listen(args: argparse.Namespace) -> int:
    input_wav = args.input_wav.expanduser() if args.input_wav else None
    if input_wav is not None and not input_wav.is_file():
        print(f"error: no existe {input_wav}", file=sys.stderr)
        return 1
    try:
        listener = Listener(
            verify_model=args.verify_model, voice=args.voice,
            target=args.target, input_wav=input_wav, play=not args.no_play,
            buffer_seconds=args.buffer_seconds, debug=args.debug,
        )
        listener.load()
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    commands: "queue.Queue[dict]" = queue.Queue()
    reader = StdinReader(commands)
    reader.start()
    try:
        if input_wav is not None:
            listener.run_wav(commands, linger_ms=args.linger_ms)
        else:
            listener.run_live(commands)
    except KeyboardInterrupt:
        pass
    finally:
        listener.capture.stop()
    return 0


def cmd_speak(args: argparse.Namespace) -> int:
    try:
        speak_text(" ".join(args.text), args.voice, play=not args.no_play)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_mic_check(args: argparse.Namespace) -> int:
    if shutil.which("pw-record") is None:
        print("error: no se encontró pw-record", file=sys.stderr)
        return 1
    import numpy as np

    seconds = max(0.5, min(30.0, args.seconds))
    samples = int(round(seconds * SAMPLE_RATE))
    fd, tmp = tempfile.mkstemp(prefix="nerivia-mic-", suffix=".wav")
    os.close(fd)
    path = Path(tmp)
    try:
        cmd = [
            "pw-record", "--rate", str(SAMPLE_RATE), "--channels", "1",
            "--format", "s16", "--sample-count", str(samples),
        ]
        if args.target:
            cmd.extend(["--target", args.target])
        cmd.append(str(path))
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE, timeout=seconds + 10)
        except subprocess.TimeoutExpired:
            print("error: pw-record tardó demasiado", file=sys.stderr)
            return 1
        if not path.is_file() or path.stat().st_size < 44:
            print("error: pw-record no escribió audio", file=sys.stderr)
            return 1
        try:
            with wave.open(str(path), "rb") as w:
                frames = w.getnframes()
                raw = w.readframes(frames)
                rate = w.getframerate()
                channels = w.getnchannels()
                width = w.getsampwidth()
        except wave.Error as exc:
            print(f"error: WAV inválido: {exc}", file=sys.stderr)
            return 1
        if frames < max(1, int(samples * 0.5)) or (rate, channels, width) != (
                SAMPLE_RATE, CHANNELS, 2):
            print(f"error: WAV inesperado ({frames} frames, {rate} Hz, "
                  f"{channels} canales, {width * 8} bits)", file=sys.stderr)
            return 1
        pcm = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
        rms = float(np.sqrt(np.mean(pcm * pcm))) if len(pcm) else 0.0
        peak = float(np.max(np.abs(pcm))) if len(pcm) else 0.0
        rms_db = 20.0 * math.log10(max(rms, 1e-9))
        peak_db = 20.0 * math.log10(max(peak, 1e-9))
        print(f"Micrófono: {seconds:.1f} s capturados a {SAMPLE_RATE} Hz mono")
        print(f"RMS: {rms_db:.1f} dBFS · pico: {peak_db:.1f} dBFS")
        if rms_db < -55.0:
            print("Señal muy baja: revisa mute, volumen o la fuente de PipeWire.")
        else:
            print("Hay señal. Para confirmar voz, habla durante la grabación.")
        return 0
    finally:
        try:
            path.unlink()
        except FileNotFoundError:
            pass


def _record_to_pcm(seconds: float, target: str | None, save: Path | None):
    """Graba con pw-record y devuelve (pcm int16, ruta_temporal_o_final)."""
    import numpy as np

    if shutil.which("pw-record") is None:
        raise RuntimeError("no se encontró pw-record (¿PipeWire está activo?)")
    seconds = max(1.0, min(30.0, seconds))
    samples = int(round(seconds * SAMPLE_RATE))
    fd, tmp = tempfile.mkstemp(prefix="nerivia-diag-", suffix=".wav")
    os.close(fd)
    tmp_path = Path(tmp)
    try:
        cmd = [
            "pw-record", "--rate", str(SAMPLE_RATE), "--channels", "1",
            "--format", "s16", "--sample-count", str(samples),
        ]
        if target:
            cmd.extend(["--target", target])
        cmd.append(str(tmp_path))
        print(f"Grabando {seconds:.1f} s... habla ahora (p. ej. «Oye Neri»).", flush=True)
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE, timeout=seconds + 10)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("pw-record tardó demasiado") from exc
        if not tmp_path.is_file() or tmp_path.stat().st_size < 44:
            raise RuntimeError("pw-record no escribió audio")
        try:
            with wave.open(str(tmp_path), "rb") as w:
                frames = w.getnframes()
                raw = w.readframes(frames)
                rate = w.getframerate()
                channels = w.getnchannels()
                width = w.getsampwidth()
        except wave.Error as exc:
            raise RuntimeError(f"WAV inválido: {exc}") from exc
        if frames < max(1, int(samples * 0.5)) or (rate, channels, width) != (
                SAMPLE_RATE, CHANNELS, 2):
            raise RuntimeError(
                f"WAV inesperado ({frames} frames, {rate} Hz, {channels} canales, "
                f"{width * 8} bits)")
        pcm = np.frombuffer(raw, dtype="<i2").astype(np.int16, copy=True)
        if save is not None:
            save = save.expanduser()
            save.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(tmp_path, save)
            return pcm, save
        return pcm, None
    finally:
        try:
            tmp_path.unlink()
        except FileNotFoundError:
            pass


def cmd_diagnose(args: argparse.Namespace) -> int:
    import numpy as np

    if args.input_wav is not None:
        path = args.input_wav.expanduser()
        if not path.is_file():
            print(f"error: no existe {path}", file=sys.stderr)
            return 1
        try:
            pcm = read_wav_16k(path)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        saved = None
        print(f"Audio de prueba: {path}", flush=True)
    else:
        try:
            pcm, saved = _record_to_pcm(args.seconds, args.target, args.save)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
    if saved is not None:
        print(f"Audio guardado en: {saved}")
    if len(pcm) == 0:
        print("error: audio vacío", file=sys.stderr)
        return 1
    samples = pcm.astype(np.float32) / 32768.0
    rms = float(np.sqrt(np.mean(samples * samples)))
    peak = float(np.max(np.abs(samples)))
    rms_db = 20.0 * math.log10(max(rms, 1e-9))
    peak_db = 20.0 * math.log10(max(peak, 1e-9))
    print(f"Audio: {len(pcm) / SAMPLE_RATE:.2f} s a {SAMPLE_RATE} Hz mono")
    print(f"Nivel total: RMS {rms_db:.1f} dBFS · pico {peak_db:.1f} dBFS")
    block = SAMPLE_RATE // 2
    for i in range(0, len(samples), block):
        chunk = samples[i:i + block]
        if len(chunk) == 0:
            continue
        brms = float(np.sqrt(np.mean(chunk * chunk)))
        bdb = 20.0 * math.log10(max(brms, 1e-9))
        bar = "#" * max(0, min(40, int((bdb + 60.0) / 1.5)))
        print(f"  {i / SAMPLE_RATE:4.1f}s {bdb:6.1f} dBFS {bar}")

    models = data_dir() / "models"
    vosk_dir = models / "vosk-model-small-es-0.42"
    whisper_dir = models / "whisper"
    try:
        from vosk import Model, SetLogLevel  # type: ignore
        SetLogLevel(-1)
        vmodel = Model(str(vosk_dir))
    except Exception as exc:  # noqa: BLE001
        print(f"Vosk: error al cargar: {exc}")
        vmodel = None
    if vmodel is not None:
        libre = " ".join(vosk_transcribe(vmodel, pcm))
        print(f"Vosk libre: {libre or '(sin texto)'}")
        con_gramatica = " ".join(vosk_transcribe(vmodel, pcm, build_wake_grammar()))
        candidato = is_wake_candidate(con_gramatica)
        print(f"Vosk wake: {con_gramatica or '(sin texto)'}"
              f" · candidato={'sí' if candidato else 'no'}")
    try:
        from faster_whisper import WhisperModel  # type: ignore
        wmodel = WhisperModel(
            args.verify_model, device="cpu", compute_type="int8",
            cpu_threads=4, download_root=str(whisper_dir),
            local_files_only=True,
        )
        wtext, wconf = whisper_transcribe(wmodel, pcm)
        print(f"Whisper {args.verify_model}: {wtext or '(sin texto)'}"
              f" · confianza heurística {wconf:.2f}")
    except Exception as exc:  # noqa: BLE001
        print(f"Whisper {args.verify_model}: error: {exc}")
    print("Si los niveles no suben al hablar, el problema es el micrófono; "
          "si suben pero no hay texto, es el reconocimiento.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Helper de voz local de Nerivia (audio, STT y TTS).")
    sub = parser.add_subparsers(dest="command", required=True)

    listen = sub.add_parser("listen", help="escuchar y emitir eventos JSONL")
    listen.add_argument("--verify-model", default="tiny",
                        help="modelo Whisper para verificar (tiny, base, small)")
    listen.add_argument("--voice", default=None,
                        help="voz Piper (nombre en models/piper o ruta .onnx)")
    listen.add_argument("--target", default=None,
                        help="nodo o serial de PipeWire para pw-record")
    listen.add_argument("--input-wav", type=Path, default=None,
                        help="probar con un WAV en vez del micrófono")
    listen.add_argument("--no-play", action="store_true",
                        help="sintetiza pero no reproduce (pruebas)")
    listen.add_argument("--buffer-seconds", type=float, default=BUFFER_SECONDS,
                        help="ventana de audio para verificar (defecto: 2.4 s)")
    listen.add_argument("--linger-ms", type=int, default=1200,
                        help="espera tras --input-wav para órdenes (defecto: 1200)")
    listen.add_argument("--debug", action="store_true",
                        help="diagnóstico por stderr (calibración, nivel, Vosk)")
    listen.set_defaults(func=cmd_listen)

    speak = sub.add_parser("speak", help="decir un texto con Piper + pw-play")
    speak.add_argument("text", nargs="+")
    speak.add_argument("--voice", default=None)
    speak.add_argument("--no-play", action="store_true")
    speak.set_defaults(func=cmd_speak)

    mic = sub.add_parser("mic-check", help="grabar y medir nivel del micrófono")
    mic.add_argument("--seconds", type=float, default=3.0)
    mic.add_argument("--target", default=None)
    mic.set_defaults(func=cmd_mic_check)

    diag = sub.add_parser(
        "diagnose",
        help="grabar unos segundos y mostrar niveles, Vosk y Whisper")
    diag.add_argument("--seconds", type=float, default=6.0)
    diag.add_argument("--target", default=None)
    diag.add_argument("--input-wav", type=Path, default=None)
    diag.add_argument("--verify-model", default="tiny")
    diag.add_argument("--save", type=Path, default=None,
                      help="guardar una copia del WAV grabado (opcional)")
    diag.set_defaults(func=cmd_diagnose)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
