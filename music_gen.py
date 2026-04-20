from transformers import pipeline
import scipy.io.wavfile
import numpy as np

def generate_music(prompt, duration=30):
    synthesiser = pipeline("text-to-audio", "facebook/musicgen-large")

    music = synthesiser(prompt, forward_params={"do_sample": True})

    # MusicGen generates for about 12s by default, but we can extend or loop
    # For simplicity, generate once
    audio = music["audio"]
    sr = music["sampling_rate"]

    # If duration > length, loop or extend, but for now, save as is
    scipy.io.wavfile.write("temp_music.wav", sr, (audio * 32767).astype(np.int16))

    return "temp_music.wav"