from audiocraft.models import AudioGen
from audiocraft.data.audio import audio_write

def generate_sfx(prompt, duration=10):
    model = AudioGen.get_pretrained("medium")
    model.set_generation_params(duration=duration)

    wav = model.generate([prompt])

    audio_write('temp_sfx', wav[0].cpu(), model.sample_rate, strategy="loudness")

    return "temp_sfx.wav"