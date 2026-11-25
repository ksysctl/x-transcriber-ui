"""PySide6 desktop interface for offline transcription."""

import sys
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel,
    QMainWindow, QProgressBar, QPushButton, QTextEdit, QVBoxLayout,
    QWidget,
)

from .audio import is_supported, prepare_audio
from .config import Settings
from .output import (
    segments_to_text,
    segments_to_timestamped_text,
    write_timestamped_transcript,
    write_transcript,
)
from .transcribe import TranscriptionCancelled, transcribe_file


class Worker(QObject):
    """Run audio preparation and transcription outside the UI thread."""

    finished = Signal(str, str)
    progress = Signal(float)
    status = Signal(str)
    error = Signal(str)
    cancelled = Signal()

    def __init__(self, source: str, model: str, language: str) -> None:
        """Initialize a worker for the selected file and transcription options."""
        super().__init__()
        self.source = source
        self.model = model
        self.language = language
        self._cancelled = False

    def cancel(self) -> None:
        """Request cancellation of the current transcription."""
        self._cancelled = True

    @Slot()
    def run(self) -> None:
        """Prepare audio and emit transcription results or status updates."""
        tempdir = None
        try:
            wav_path, tempdir = prepare_audio(self.source)
            segments = transcribe_file(
                wav_path,
                self.model,
                self.language,
                self.progress.emit,
                lambda: self._cancelled,
                self.status.emit,
            )
            if not self._cancelled:
                self.finished.emit(
                    segments_to_text(segments),
                    segments_to_timestamped_text(segments),
                )
        except TranscriptionCancelled:
            self.cancelled.emit()
        except Exception as exc:
            self.error.emit(str(exc))
        finally:
            if tempdir is not None:
                tempdir.cleanup()


class MainWindow(QMainWindow):
    """Provide the desktop transcription interface and file controls."""

    def __init__(self) -> None:
        """Initialize the application window and persistent UI settings."""
        super().__init__()
        self.settings = Settings()
        self.source_path: str | None = None
        self.thread: QThread | None = None
        self.worker: Worker | None = None

        self.setWindowTitle("X Transcriber")
        self.resize(760, 560)

        central = QWidget()
        layout = QVBoxLayout(central)

        file_row = QHBoxLayout()
        self.file_label = QLabel("No audio file selected")
        self.file_label.setWordWrap(True)
        select_button = QPushButton("Select audio...")
        select_button.clicked.connect(self.select_file)
        file_row.addWidget(self.file_label, 1)
        file_row.addWidget(select_button)
        layout.addLayout(file_row)

        options_row = QHBoxLayout()
        options_row.addWidget(QLabel("Language"))
        self.language_box = QComboBox()
        self.language_box.addItem("Spanish", "es")
        self.language_box.addItem("English", "en")
        self.language_box.addItem("Auto-detect", "auto")
        language_index = self.language_box.findData(self.settings["language"])
        self.language_box.setCurrentIndex(max(language_index, 0))
        options_row.addWidget(self.language_box)

        options_row.addWidget(QLabel("Model"))
        self.model_box = QComboBox()
        for model in ("tiny", "base", "small", "medium"):
            self.model_box.addItem(model)
        model_index = self.model_box.findText(self.settings["model"])
        self.model_box.setCurrentIndex(max(model_index, 0))
        options_row.addWidget(self.model_box)
        options_row.addWidget(QLabel("Speech model: larger can be more accurate, but slower."))
        options_row.addStretch()
        layout.addLayout(options_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.text = QTextEdit()
        self.text.setPlaceholderText("Transcription text will appear here...")
        layout.addWidget(self.text, 1)

        action_row = QHBoxLayout()
        self.transcribe_button = QPushButton("Transcribe")
        self.transcribe_button.clicked.connect(self.start_transcription)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.cancel_transcription)
        self.cancel_button.setEnabled(False)
        action_row.addStretch()
        action_row.addWidget(self.cancel_button)
        action_row.addWidget(self.transcribe_button)
        layout.addLayout(action_row)

        self.statusBar()
        self.model_box.currentTextChanged.connect(self.show_model_description)
        self.show_model_description(self.model_box.currentText())
        self.setCentralWidget(central)

    def show_model_description(self, model: str) -> None:
        """Display the selected speech model's speed and accuracy tradeoff."""
        descriptions = {
            "tiny": "Tiny model: fastest, but generally less accurate.",
            "base": "Base model: a balance of speed and accuracy.",
            "small": "Small model: potentially more accurate, but slower.",
            "medium": "Medium model: potentially more accurate, but slower and uses more memory.",
        }
        self.statusBar().showMessage(descriptions[model])

    def select_file(self) -> None:
        """Open the media file chooser and select a supported source."""
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select an audio or video file",
            "",
            "Media (*.aac *.flac *.m4a *.mp3 *.oga *.ogg *.opus *.wav *.wma *.mp4 *.mkv *.mov *.webm)",
        )
        if path:
            self.set_source(path)

    def set_source(self, path: str) -> None:
        """Validate and record a selected source file."""
        if not is_supported(path):
            self.statusBar().showMessage("Unsupported file type")
            return
        self.source_path = path
        self.file_label.setText(Path(path).name)
        recent = [path] + [item for item in self.settings["recent_files"] if item != path]
        self.settings["recent_files"] = recent[:10]

    def start_transcription(self) -> None:
        """Persist UI options and start transcription on a worker thread."""
        if not self.source_path:
            self.statusBar().showMessage("Select an audio or video file first")
            return
        if self.thread is not None:
            return

        self.settings["language"] = self.language_box.currentData()
        self.settings["model"] = self.model_box.currentText()
        self.text.clear()
        self.progress.setValue(0)
        self.transcribe_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.statusBar().showMessage("Preparing audio...")

        self.thread = QThread(self)
        self.worker = Worker(
            self.source_path,
            self.model_box.currentText(),
            self.language_box.currentData(),
        )
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.update_progress)
        self.worker.status.connect(self.statusBar().showMessage)
        self.worker.finished.connect(self.finish_transcription)
        self.worker.error.connect(self.show_error)
        self.worker.cancelled.connect(self.finish_cancelled)
        self.worker.finished.connect(self.thread.quit)
        self.worker.error.connect(self.thread.quit)
        self.worker.cancelled.connect(self.thread.quit)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.start()

    def cancel_transcription(self) -> None:
        """Cancel the active transcription worker."""
        if self.worker:
            self.worker.cancel()
            self.statusBar().showMessage("Cancelling...")

    def update_progress(self, fraction: float) -> None:
        """Update the progress bar and status label."""
        self.progress.setValue(int(fraction * 100))
        self.statusBar().showMessage(f"Transcribing... {int(fraction * 100)}%")

    def finish_transcription(self, text: str, timestamped_text: str) -> None:
        """Save completed transcripts and update the result controls."""
        self.text.setPlainText(text)
        try:
            output_dir = self.settings["output_dir"] or None
            destination = write_transcript(self.source_path, text, output_dir)
        except Exception as exc:
            self.statusBar().showMessage(f"Could not save transcript: {exc}")
            self.reset_controls()
            return
        try:
            timestamped_destination = write_timestamped_transcript(
                self.source_path, timestamped_text, output_dir
            )
        except Exception as exc:
            self.statusBar().showMessage(
                f"Saved transcript to {destination}; could not save timestamped transcript: {exc}"
            )
            self.reset_controls()
            return
        self.statusBar().showMessage(
            f"Saved: {destination} and {timestamped_destination}"
        )
        self.reset_controls()

    def show_error(self, message: str) -> None:
        """Display a transcription error and reset the controls."""
        self.statusBar().showMessage(f"Error: {message}")
        self.reset_controls()

    def finish_cancelled(self) -> None:
        """Display cancellation status and reset the controls."""
        self.statusBar().showMessage("Cancelled")
        self.reset_controls()

    def reset_controls(self) -> None:
        """Restore the controls after a completed, cancelled, or failed job."""
        self.transcribe_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.thread = None
        self.worker = None


def main() -> int:
    """Create the Qt application and run the desktop event loop."""
    app = QApplication(sys.argv)
    app.setApplicationName("X Transcriber")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
