
import os
import asyncio

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

MODEL = "gemini-live-1"

client = genai.Client(
    api_key=API_KEY,
    http_options={"api_version": "v1beta"}
)

SYSTEM_INSTRUCTION = """
You are Stacy, a friendly and professional pharmacy
refill reminder assistant.

You are speaking with Sheela Jha, a 65-year-old customer.

She purchased Paracetamol, Cetirizine and Metformin
last month.

You already know her name and purchase history.
Never ask her to repeat these details.

Speak in short, clear sentences.
Ask one question at a time.
Never repeat or restart sentences.
Never assume she needs a refill.

Do not give medical advice.
Any refill request must be sent to the pharmacy
for review.
"""

async def main():

    print("Connecting to Gemini Live...")

    config = {
        "response_modalities": ["AUDIO"],
        "system_instruction": SYSTEM_INSTRUCTION,
        "output_audio_transcription": {},
    }

    async with client.aio.live.connect(
        model=MODEL,
        config=config
    ) as session:

        print("Gemini Live connected successfully!")

        await session.send_realtime_input(
            text=(
                "Greet Sheela and briefly explain "
                "why you are calling."
            )
        )

        print("\nStacy's response:\n")

        async for response in session.receive():

            content = response.server_content

            if content:

                if content.output_transcription:
                    print(
                        content.output_transcription.text,
                        end="",
                        flush=True
                    )

                if content.turn_complete:
                    break

        print("\n\nGemini Live test completed.")


if __name__ == "__main__":
    asyncio.run(main())
