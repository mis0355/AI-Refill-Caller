
import subprocess


def speak(text, voice="Samantha", rate=180):

    if not text:
        return

    subprocess.run(
        [
            "say",
            "-v", voice,
            "-r", str(rate),
            text
        ],
        check=True
    )


if __name__ == "__main__":

    message = (
        "Hello! This is a simulated refill reminder "
        "from your demo pharmacy. "
        "Would you like us to prepare a refill request?"
    )

    print("Speaking test message...")

    speak(message)

    print("Speech test completed.")
