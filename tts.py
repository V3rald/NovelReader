import queue
import threading

import numpy as np
import sounddevice as sd
from kokoro import KPipeline

SAMPLE_RATE = 24000
BLOCK = SAMPLE_RATE // 10
DASH_PAUSE = 0.2


class TTSEngine:
    def __init__(self, voice="am_michael"):
        self.voice = voice
        self.pipeline = KPipeline(lang_code="a")
        self._stop = threading.Event()

    def speak(self, text):
        self._stop.clear()
        audio_queue = queue.Queue(maxsize=4)

        def put(chunk):
            while not self._stop.is_set():
                try:
                    audio_queue.put(chunk, timeout=0.1)
                    return True
                except queue.Full:
                    continue
            return False

        def producer():
            parts = [p.strip() for p in text.split("—")]
            silence = np.zeros(int(SAMPLE_RATE * DASH_PAUSE), dtype=np.float32)

            for i, part in enumerate(parts):
                if part:
                    for _, _, audio in self.pipeline(part, voice=self.voice):
                        chunk = audio.cpu().numpy().astype(np.float32)
                        if not put(chunk):
                            return
                if i < len(parts) - 1:
                    if not put(silence):
                        return

            audio_queue.put(None)

        threading.Thread(target=producer, daemon=True).start()

        with sd.OutputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32") as stream:
            while not self._stop.is_set():
                try:
                    chunk = audio_queue.get(timeout=0.1)
                except queue.Empty:
                    continue
                if chunk is None:
                    break
                for i in range(0, len(chunk), BLOCK):
                    if self._stop.is_set():
                        return
                    stream.write(chunk[i:i + BLOCK].reshape(-1, 1))

    def stop(self):
        self._stop.set()
