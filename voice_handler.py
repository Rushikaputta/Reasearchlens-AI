import whisper
import warnings
from googletrans import Translator

warnings.filterwarnings("ignore")

class VoiceHandler:
    def __init__(self, model_size="base"):
        # Load base model for quick local transcription
        self.model = whisper.load_model(model_size)
        self.translator = Translator()

    def process_voice_to_text(self, audio_path):
        """
        Transcribes voice (English or Telugu) and translates to English if necessary.
        """
        result = self.model.transcribe(audio_path)
        transcribed_text = result["text"]
        
        # Translate the transcribed text to English using googletrans
        translation = self.translator.translate(transcribed_text, dest="en")
        
        return {
            "original_text": transcribed_text,
            "translated_english": translation.text
        }
