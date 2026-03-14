import asyncio
import edge_tts
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
import os
import time

class AudioModule:
    def __init__(self, model_size="base"):
        self.stt_model = WhisperModel(model_size, device="cpu", compute_type="int8")
        self.sample_rate = 16000

    def record_audio(self, duration=5):
        recording = sd.rec(int(duration * self.sample_rate), samplerate=self.sample_rate, channels=1)
        sd.wait()
        return recording.flatten()

    def listen_until_silence(self, silence_threshold=0.01, silence_duration=5.0):
        print(f"Listening... (will stop after {silence_duration}s of silence)")
        audio_buffer = []
        
        silence_start_time = None
        
        def callback(indata, frames, time_info, status):
            nonlocal silence_start_time
            volume_norm = np.linalg.norm(indata) / np.sqrt(len(indata))
            audio_buffer.append(indata.copy())
            
            if volume_norm < silence_threshold:
                if silence_start_time is None:
                    silence_start_time = time.time()
            else:
                silence_start_time = None

        with sd.InputStream(samplerate=self.sample_rate, channels=1, callback=callback):
            while True:
                sd.sleep(100)
                if silence_start_time and (time.time() - silence_start_time) > silence_duration:
                    break
        
        return np.concatenate(audio_buffer).flatten()

    def transcribe(self, audio_data):
        segments, _ = self.stt_model.transcribe(audio_data, beam_size=5)
        return " ".join([segment.text for segment in segments])

    async def speak(self, text, output_file="response.mp3"):
        communicate = edge_tts.Communicate(text, "en-US-AndrewNeural")
        await communicate.save(output_file)
        if os.path.exists(output_file):
            process = await asyncio.create_subprocess_exec(
                "afplay", output_file,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL
            )
            await process.wait()

if __name__ == "__main__":
    audio = AudioModule()
    print("Test: Speak and then stay quiet for 5 seconds...")
    audio_data = audio.listen_until_silence()
    print("Transcribing...")
    text = audio.transcribe(audio_data)
    print(f"You said: {text}")
    asyncio.run(audio.speak(f"You said: {text}"))
