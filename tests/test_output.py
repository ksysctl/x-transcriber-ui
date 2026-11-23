from pathlib import Path
import tempfile

from x_transcriber_ui.output import (
    segments_to_text,
    segments_to_timestamped_text,
    text_output_path,
    timestamped_text_output_path,
    write_timestamped_transcript,
    write_transcript,
)
from x_transcriber_ui.transcribe import TranscriptSegment


def test_output_path_is_next_to_source():
    source = Path("/tmp/example.m4a")
    assert text_output_path(source) == Path("/tmp/example.txt")


def test_output_path_uses_selected_directory():
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "meeting.wav"
        assert text_output_path(source, directory) == Path(directory) / "meeting.txt"
        assert timestamped_text_output_path(source, directory) == Path(directory) / "meeting-timestamps.txt"


def test_write_transcript_creates_newline_terminated_file():
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "meeting.wav"
        destination = write_transcript(source, "Hola mundo")
        assert destination.read_text(encoding="utf-8") == "Hola mundo\n"


def test_timestamped_text_includes_approximate_segment_start():
    segments = [
        TranscriptSegment(1.9, " Hola mundo."),
        TranscriptSegment(3661.2, " Buenas noches."),
    ]

    assert segments_to_text(segments) == "Hola mundo.\nBuenas noches."
    assert segments_to_timestamped_text(segments) == (
        "[00:00:01] Hola mundo.\n[01:01:01] Buenas noches."
    )


def test_write_timestamped_transcript_creates_timestamped_file():
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "meeting.wav"
        destination = write_timestamped_transcript(
            source, "[00:00:02] Hola mundo."
        )

        assert destination == Path(directory) / "meeting-timestamps.txt"
        assert destination.read_text(encoding="utf-8") == "[00:00:02] Hola mundo.\n"
