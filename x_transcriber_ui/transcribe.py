"""Faster-Whisper transcription and cancellation support."""

from typing import NamedTuple


class TranscriptSegment(NamedTuple):
    """A transcript segment with its start time and text."""

    start: float
    text: str


class TranscriptionCancelled(RuntimeError):
    """Raised when a transcription job is cancelled."""

    pass


def transcribe_file(
    wav_path,
    model_name: str,
    language: str,
    progress_callback,
    cancel_check,
    status_callback,
):
    """Transcribe a WAV file and report progress through callbacks."""
    try:
        from faster_whisper import WhisperModel
        from faster_whisper.utils import download_model
        from huggingface_hub.errors import LocalEntryNotFoundError
    except ImportError as exc:
        raise RuntimeError(
            "The faster-whisper package is missing. Install the application dependencies."
        ) from exc

    try:
        download_model(model_name, local_files_only=True)
    except LocalEntryNotFoundError:
        status_callback(
            f"Downloading {model_name} model (first use may take a while)..."
        )
    else:
        status_callback(f"Loading {model_name} model...")

    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    status_callback("Transcribing...")
    selected_language = None if language == "auto" else language
    segments, info = model.transcribe(
        str(wav_path),
        language=selected_language,
        beam_size=5,
        vad_filter=True,
    )

    output: list[TranscriptSegment] = []
    duration = max(float(info.duration or 0), 1.0)
    for segment in segments:
        if cancel_check():
            raise TranscriptionCancelled()
        text = segment.text.strip()
        if text:
            output.append(TranscriptSegment(float(segment.start), text))
        progress_callback(min(segment.end / duration, 1.0))
    progress_callback(1.0)
    return output
