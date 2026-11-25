"""Audio file validation and FFmpeg-based WAV preparation."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile


AUDIO_EXTENSIONS = {
    ".aac", ".flac", ".m4a", ".mp3", ".oga", ".ogg", ".opus",
    ".wav", ".wma", ".mp4", ".mkv", ".mov", ".webm",
}


def is_supported(path: str | Path) -> bool:
    """Return whether a path has one of the supported media extensions."""
    return Path(path).suffix.lower() in AUDIO_EXTENSIONS


def prepare_audio(path: str | Path) -> tuple[Path, tempfile.TemporaryDirectory]:
    """Convert a media file to the mono 16 kHz WAV format used by Whisper."""
    app_dir = Path(os.environ.get("APPDIR", ""))
    bundled_ffmpeg = app_dir / "usr" / "bin" / "ffmpeg"
    ffmpeg = str(bundled_ffmpeg) if bundled_ffmpeg.is_file() else shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed")

    source = Path(path).expanduser().resolve()
    tempdir = tempfile.TemporaryDirectory(prefix="x-transcriber-")
    wav_path = Path(tempdir.name) / "audio.wav"
    command = [
        ffmpeg, "-v", "error", "-y", "-i", str(source),
        "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        str(wav_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        tempdir.cleanup()
        raise RuntimeError(result.stderr.strip() or "FFmpeg could not decode the file")
    return wav_path, tempdir
