"""Tests for supported media files and Faster-Whisper audio decoding."""

import wave

from faster_whisper.audio import decode_audio

from x_transcriber_ui.audio import is_supported


def test_faster_whisper_decodes_audio_file(tmp_path):
    """Decode a generated WAV file into the expected sample shape."""
    audio_path = tmp_path / "sample.wav"
    with wave.open(str(audio_path), "wb") as audio_file:
        audio_file.setnchannels(1)
        audio_file.setsampwidth(2)
        audio_file.setframerate(16000)
        audio_file.writeframes(b"\0\0" * 160)

    decoded = decode_audio(str(audio_path))

    assert decoded.shape == (160,)


def test_supported_extensions():
    """Recognize supported audio and video extensions case-insensitively."""
    assert is_supported("recording.mp3")
    assert is_supported("lecture.MP4")


def test_unsupported_extension():
    """Reject unsupported file extensions."""
    assert not is_supported("notes.pdf")
