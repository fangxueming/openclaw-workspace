from pydub import AudioSegment
from pydub.playback import play
import os

# Convert ogg to wav using pydub
ogg_file = r"C:\Users\18757\.openclaw\media\inbound\c9473ef3-8049-4fab-8d96-f70f02f4a69f.ogg"
wav_file = r"C:\Users\18757\.openclaw\media\inbound\c9473ef3-8049-4fab-8d96-f70f02f4a69f.wav"

# Load and convert
sound = AudioSegment.from_file(ogg_file, format="ogg")
sound.export(wav_file, format="wav")
print(f"Converted to {wav_file}")

# Try to play
try:
    play(sound)
    print("Played successfully")
except Exception as e:
    print(f"Play error: {e}")
