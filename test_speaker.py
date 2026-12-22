
import sounddevice as sd
import numpy as np

SAMPLE_RATE = 24000
DURATION = 2

print("Playing speaker test...")

frequency = 440
time = np.arange(int(SAMPLE_RATE * DURATION)) / SAMPLE_RATE

audio = 0.2 * np.sin(2 * np.pi * frequency * time)

sd.play(
    audio.astype(np.float32),
    samplerate=SAMPLE_RATE,
    device=1
)

sd.wait()

print("Speaker test completed!")
