"""Tests for Faster-Whisper status reporting and transcription setup."""

from types import SimpleNamespace

import faster_whisper
import faster_whisper.utils
import pytest
from huggingface_hub.errors import LocalEntryNotFoundError

from x_transcriber_ui.transcribe import transcribe_file


@pytest.mark.parametrize(
    ("cache_lookup", "expected_status"),
    [
        (lambda *_args, **_kwargs: "/cached/model", "Loading tiny model..."),
        (
            lambda *_args, **_kwargs: (_ for _ in ()).throw(
                LocalEntryNotFoundError("model not cached")
            ),
            "Downloading tiny model (first use may take a while)...",
        ),
    ],
)
def test_transcribe_reports_model_load_status(
    monkeypatch, cache_lookup, expected_status
):
    """Report loading or downloading status before transcription starts."""
    class FakeModel:
        """Minimal Whisper model replacement for status tests."""

        def __init__(self, *_args, **_kwargs):
            """Accept the constructor arguments used by transcribe_file."""
            pass

        def transcribe(self, *_args, **_kwargs):
            """Return an empty segment iterator for the test model."""
            return iter(()), SimpleNamespace(duration=0)

    monkeypatch.setattr(faster_whisper, "WhisperModel", FakeModel)
    monkeypatch.setattr(faster_whisper.utils, "download_model", cache_lookup)
    statuses = []

    transcribe_file(
        "audio.wav",
        "tiny",
        "auto",
        lambda _fraction: None,
        lambda: False,
        statuses.append,
    )

    assert statuses == [expected_status, "Transcribing..."]
