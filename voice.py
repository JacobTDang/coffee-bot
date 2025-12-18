import whisper
import pyttsx3
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import tempfile
import os
from ai_barista import ai_barista


class Voice:

  def __init__(self):
    # for now load in, but change to lazy loading later
    self.whisper_model = whisper.load_model('small')

    self.tts = pyttsx3.init() # setting up voice
    self.setup_voice()

    self.coffee_ai = ai_barista()

  def record_audio(self, duration=None, sample_rate=16000):
    chunk_duration = 0.5
    silence_threshold = 0.01
    max_silence_chunks = 4

    audio_chunks = []
    silence_count = 0

    while True:
      chunk = sd.rec(int(chunk_duration * sample_rate),
                     samplerate=sample_rate,
                     channels=1,
                     dtype=np.float32
                     )
      sd.wait()
      audio_chunks.append(chunk)

      # check if the chunk is mostly silent
      if np.max(np.abs(chunk)) < silence_threshold:
        silence_count += 1
        if silence_count >= max_silence_chunks:
          break
      else:
        silence_count = 0

    return np.concatenate(audio_chunks), sample_rate

  def setup_voice(self):
    # configure the tts voice
    try:
      voices = self.tts.getProperty('voices')

      print(f"Voices type: {type(voices)}")
      print(f"Voices value: {voices}")

      if voices is None:
        print("voices is None - using default voice")
        self.tts.setProperty('rate', 180)
        return

      if not voices:
        print("No voices available - using default voice")
        self.tts.setProperty('rate', 180)
        return

      if not isinstance(voices, (list, tuple)):
        print(f"Unexpected voices type: {type(voices)}")
        self.tts.setProperty('rate', 180)
        return

      print(f"Found {len(voices)} voices:")
      for i, voice in enumerate(voices):
        try:
          print(f"  {i}: {getattr(voice, 'name', 'Unknown')}")
        except Exception as ve:
          print(f"  {i}: Error reading voice - {ve}")

      # Try to find Zira (female voice) first
      zira_voice = None
      for voice in voices:
        if 'zira' in getattr(voice, 'name', '').lower():
          zira_voice = voice
          break
      
      if zira_voice:
        try:
          self.tts.setProperty('voice', zira_voice.id)
          print(f"Using female voice: {getattr(zira_voice, 'name', 'Unknown')}")
        except Exception as e:
          print(f"Could not set voice: {e}")
      elif len(voices) > 0:
        try:
          self.tts.setProperty('voice', voices[0].id)
          print(f"Using first voice: {getattr(voices[0], 'name', 'Unknown')}")
        except Exception as e:
          print(f"Could not set voice: {e}")

      self.tts.setProperty('rate', 180)

    except Exception as e:
      print(f"Voice setup error: {e}")
      print("Using system default voice")
      try:
        self.tts.setProperty('rate', 180)
      except:
        pass
if __name__ == "__main__":
  voice = Voice()
