
import sounddevice as sd
import numpy as np

SAMPLE_RATE = 16000
DURATION = 5

print("Recording for 5 seconds...")
print("Please speak something.")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    device=0
)

sd.wait()

print("\nRecording completed!")

volume = np.max(np.abs(audio))

print("Maximum audio level:", volume)

if volume > 0.01:
    print("SUCCESS: Microphone is capturing your voice.")
else:
    print("WARNING: Very low audio detected. Check microphone permissions.")
