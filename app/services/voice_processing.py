
from faster_whisper import WhisperModel

# Load the model only when transcription is requested.
model = None


def get_whisper_model():
    global model

    if model is None:
        model = WhisperModel(
            "small",
            device="cpu",
            compute_type="int8"
        )

    return model


def transcribe_audio(file_path: str) -> dict:
    whisper_model = get_whisper_model()

    segments, info = whisper_model.transcribe(
        file_path,
        beam_size=5,
        language="en"
    )

    transcription = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    if not transcription:
        raise ValueError("No speech detected in the audio.")

    return {
        "transcription": transcription,
        "language": info.language,
        "language_probability": info.language_probability
    }
