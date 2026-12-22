
import sounddevice as sd
import numpy as np
import time

MIC_DEVICE = 0
SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
VOICE_THRESHOLD = 0.012

print("Microphone test started.")
print("Speak something. Press Ctrl+C to stop.\n")

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=CHUNK_SIZE,
        device=MIC_DEVICE
    ) as mic:

        while True:
            audio, overflow = mic.read(CHUNK_SIZE)

            audio_float = audio.astype(np.float32) / 32768.0
            rms = np.sqrt(np.mean(audio_float ** 2))

            status = (
                "VOICE DETECTED"
                if rms > VOICE_THRESHOLD
                else "Silence"
            )

            print(
                f"Volume: {rms:.5f} | {status}",
                flush=True
            )

            time.sleep(0.05)

except KeyboardInterrupt:
    print("\nMicrophone test stopped.")

except Exception as error:
    print("Error:", repr(error))
