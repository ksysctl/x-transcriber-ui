"""Build transcript output paths and serialize transcript text."""

from collections.abc import Iterable
from pathlib import Path

from .transcribe import TranscriptSegment


def text_output_path(source: str | Path, output_dir: str | Path | None = None) -> Path:
    """Return the destination path for a plain-text transcript."""
    source = Path(source)
    directory = Path(output_dir).expanduser() if output_dir else source.parent
    directory.mkdir(parents=True, exist_ok=True)
    return directory / f"{source.stem}.txt"


def timestamped_text_output_path(
    source: str | Path, output_dir: str | Path | None = None
) -> Path:
    """Return the destination path for a timestamped transcript."""
    source = Path(source)
    directory = Path(output_dir).expanduser() if output_dir else source.parent
    directory.mkdir(parents=True, exist_ok=True)
    return directory / f"{source.stem}-timestamps.txt"


def segments_to_text(segments: Iterable[TranscriptSegment]) -> str:
    """Combine transcript segments into plain text."""
    return "\n".join(segment.text.strip() for segment in segments if segment.text.strip())


def segments_to_timestamped_text(segments: Iterable[TranscriptSegment]) -> str:
    """Format transcript segments with HH:MM:SS timestamp prefixes."""
    lines = []
    for segment in segments:
        text = segment.text.strip()
        if text:
            total_seconds = max(0, int(segment.start))
            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            lines.append(f"[{hours:02}:{minutes:02}:{seconds:02}] {text}")
    return "\n".join(lines)


def write_transcript(
    source: str | Path, text: str, output_dir: str | Path | None = None
) -> Path:
    """Write a plain-text transcript to a unique destination path."""
    return _write_unique_text(text_output_path(source, output_dir), text)


def write_timestamped_transcript(
    source: str | Path, text: str, output_dir: str | Path | None = None
) -> Path:
    """Write a timestamped transcript to a unique destination path."""
    return _write_unique_text(timestamped_text_output_path(source, output_dir), text)


def _write_unique_text(destination: Path, text: str) -> Path:
    counter = 1
    original = destination
    while destination.exists():
        destination = original.with_name(f"{original.stem}-{counter}{original.suffix}")
        counter += 1
    destination.write_text(text.rstrip() + "\n", encoding="utf-8")
    return destination
