
import asyncio
import os

import numpy as np
import sounddevice as sd
from dotenv import load_dotenv
from google import genai
from google.genai import types


# =========================================================
# 1. CONFIGURATION
# =========================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Check your .env file."
    )

MODEL_NAME = "gemini-live-1"

MIC_DEVICE = 0
SPEAKER_DEVICE = 1

INPUT_SAMPLE_RATE = 16000
OUTPUT_SAMPLE_RATE = 24000

CHANNELS = 1
CHUNK_SIZE = 1024

VOICE_THRESHOLD = 0.020
VOICE_CONFIRMATION_CHUNKS = 3

client = genai.Client(
    api_key=API_KEY,
    http_options={"api_version": "v1beta"}
)


# =========================================================
# 2. STACY'S INSTRUCTIONS
# =========================================================

SYSTEM_INSTRUCTION = """
You are Stacy, a friendly and professional pharmacy
refill reminder assistant.

You are speaking with a customer named Sheela.

Your responsibilities:

1. Greet Sheela naturally.
2. Introduce yourself as Stacy from the pharmacy.
3. Explain that you are calling to check whether she
   would like to review a possible medicine refill.
4. Ask one question at a time.
5. Listen carefully to the customer's response.
6. Speak naturally, politely and clearly.
7. Never assume that a medicine is being taken.
8. Never assume a medicine is finished or needs a refill.
9. Never recommend changing dosage or stopping medicine.
10. If the customer wants a refill, explain that the
    request can be sent to the pharmacy for review.
11. Never claim that a prescription has been approved
    or medicine has been dispensed.
12. Respect a customer's decision to decline.
13. Respect requests not to receive future calls.

Keep responses short and conversational.

Your name is Stacy. Never introduce yourself as Gemini.
"""


# =========================================================
# 3. SHARED STATE
# =========================================================

audio_queue = asyncio.Queue()

listening_event = asyncio.Event()
stop_event = asyncio.Event()


# =========================================================
# 4. MICROPHONE INPUT
# =========================================================

async def send_microphone(session):

    print("Microphone ready.", flush=True)
    print("Speak after Stacy finishes.\n", flush=True)

    consecutive_voice_chunks = 0
    voice_detected = False

    try:

        with sd.InputStream(
            samplerate=INPUT_SAMPLE_RATE,
            channels=CHANNELS,
            dtype="int16",
            blocksize=CHUNK_SIZE,
            device=MIC_DEVICE
        ) as microphone:

            while not stop_event.is_set():

                await listening_event.wait()

                if stop_event.is_set():
                    break

                audio, overflowed = await asyncio.to_thread(
                    microphone.read,
                    CHUNK_SIZE
                )

                if stop_event.is_set():
                    break

                # Avoid sending a chunk after Stacy starts.
                if not listening_event.is_set():
                    continue

                audio_float = (
                    audio.astype(np.float32) / 32768.0
                )

                rms = float(
                    np.sqrt(np.mean(audio_float ** 2))
                )

                if rms > VOICE_THRESHOLD:

                    consecutive_voice_chunks += 1

                    if (
                        consecutive_voice_chunks
                        >= VOICE_CONFIRMATION_CHUNKS
                        and not voice_detected
                    ):

                        print(
                            "\n[VOICE DETECTED] Listening to you...",
                            flush=True
                        )

                        voice_detected = True

                else:

                    consecutive_voice_chunks = 0
                    voice_detected = False

                # Send microphone audio to Gemini.
                await session.send_realtime_input(
                    audio=types.Blob(
                        data=audio.tobytes(),
                        mime_type="audio/pcm;rate=16000"
                    )
                )

    except asyncio.CancelledError:
        raise

    except Exception as error:

        print(
            "\nMicrophone error:",
            repr(error),
            flush=True
        )

        stop_event.set()


# =========================================================
# 5. SPEAKER PLAYBACK
# =========================================================

async def play_audio():

    print("Speaker playback ready.", flush=True)

    try:

        with sd.OutputStream(
            samplerate=OUTPUT_SAMPLE_RATE,
            channels=CHANNELS,
            dtype="int16",
            device=SPEAKER_DEVICE
        ) as speaker:

            while True:

                audio_chunk = await audio_queue.get()

                try:

                    if audio_chunk is None:
                        break

                    # Convert Gemini bytes into int16 samples.
                    audio_array = np.frombuffer(
                        audio_chunk,
                        dtype="<i2"
                    )

                    audio_array = audio_array.reshape(-1, 1)

                    await asyncio.to_thread(
                        speaker.write,
                        audio_array
                    )

                finally:
                    audio_queue.task_done()

    except asyncio.CancelledError:
        raise

    except Exception as error:

        print(
            "\nSpeaker error:",
            repr(error),
            flush=True
        )

        stop_event.set()


# =========================================================
# 6. PROCESS ONE GEMINI RESPONSE
# =========================================================

async def process_response(response):

    content = response.server_content

    if content is None:
        return

    # Customer transcription.
    if content.input_transcription:

        customer_text = content.input_transcription.text

        if customer_text:
            print(
                f"\nYou said: {customer_text}",
                flush=True
            )

    # Stacy transcription.
    if content.output_transcription:

        assistant_text = content.output_transcription.text

        if assistant_text:
            print(
                f"\nStacy: {assistant_text}",
                flush=True
            )

    # Interruption.
    if content.interrupted:

        print(
            "\n[Stacy interrupted]",
            flush=True
        )

        # Discard audio that has not played yet.
        while not audio_queue.empty():

            try:
                audio_queue.get_nowait()
                audio_queue.task_done()

            except asyncio.QueueEmpty:
                break

        listening_event.set()
        return

    # Audio response.
    if content.model_turn:

        # Pause microphone while Stacy speaks.
        listening_event.clear()

        for part in content.model_turn.parts:

            if (
                part.inline_data is not None
                and part.inline_data.data
            ):

                await audio_queue.put(
                    part.inline_data.data
                )

    # End of Stacy's turn.
    if content.turn_complete:

        await audio_queue.join()

        print(
            "\n[Stacy finished. Your turn to speak.]",
            flush=True
        )

        listening_event.set()


# =========================================================
# 7. CONTINUOUS GEMINI RECEIVER
# =========================================================

async def receive_response(session):

    print("Waiting for Stacy's response...\n", flush=True)

    while not stop_event.is_set():

        try:

            response_received = False

            # Listen for the next response.
            async for response in session.receive():

                if stop_event.is_set():
                    break

                response_received = True

                await process_response(response)

            if stop_event.is_set():
                break

            # Some SDK versions finish the receive iterator
            # at the end of a turn. Re-enter it for the next turn.
            if not response_received:

                print(
                    "\n[DEBUG] Receive iterator returned no response.",
                    flush=True
                )

                await asyncio.sleep(0.1)

        except asyncio.CancelledError:
            raise

        except Exception as error:

            print(
                "\nGemini response error:",
                repr(error),
                flush=True
            )

            stop_event.set()
            break

    print(
        "\n[DEBUG] Gemini receiver stopped.",
        flush=True
    )


# =========================================================
# 8. MAIN APPLICATION
# =========================================================

async def main():

    print("\n" + "=" * 55)
    print("          AI PHARMACY REFILL CALLER")
    print("=" * 55)

    print("\nAgent: Stacy")
    print("Customer: Sheela")
    print("Engine: Gemini Live API")
    print("\nConnecting to Gemini...\n")

    config = types.LiveConnectConfig(

        response_modalities=[
            types.Modality.AUDIO
        ],

        system_instruction=SYSTEM_INSTRUCTION,

        speech_config=types.SpeechConfig(

            voice_config=types.VoiceConfig(

                prebuilt_voice_config=(
                    types.PrebuiltVoiceConfig(
                        voice_name="Aoede"
                    )
                )
            )
        ),

        input_audio_transcription=(
            types.AudioTranscriptionConfig()
        ),

        output_audio_transcription=(
            types.AudioTranscriptionConfig()
        )
    )

    microphone_task = None
    playback_task = None
    receiver_task = None

    try:

        async with client.aio.live.connect(
            model=MODEL_NAME,
            config=config
        ) as session:

            print(
                "[CONNECTED] Gemini Live session started.",
                flush=True
            )

            playback_task = asyncio.create_task(
                play_audio()
            )

            receiver_task = asyncio.create_task(
                receive_response(session)
            )

            microphone_task = asyncio.create_task(
                send_microphone(session)
            )

            # Start Stacy's conversation.
            await session.send_realtime_input(
                text=(
                    "Start the pharmacy refill conversation. "
                    "Greet Sheela and introduce yourself as Stacy."
                )
            )

            # Keep main alive while receiver is active.
            await receiver_task

    except KeyboardInterrupt:

        print(
            "\nStopping the conversation...",
            flush=True
        )

    except Exception as error:

        print(
            "\nApplication error:",
            repr(error),
            flush=True
        )

    finally:

        stop_event.set()
        listening_event.set()

        # Cancel input and receiver tasks.
        for task in (
            microphone_task,
            receiver_task
        ):

            if task is not None and not task.done():
                task.cancel()

        for task in (
            microphone_task,
            receiver_task
        ):

            if task is not None:

                try:
                    await task

                except asyncio.CancelledError:
                    pass

                except Exception:
                    pass

        # Finish speaker playback.
        if playback_task is not None:

            if not playback_task.done():

                try:
                    await asyncio.wait_for(
                        audio_queue.join(),
                        timeout=3
                    )

                except asyncio.TimeoutError:
                    pass

                await audio_queue.put(None)

                try:

                    await asyncio.wait_for(
                        playback_task,
                        timeout=5
                    )

                except asyncio.TimeoutError:

                    playback_task.cancel()

                    try:
                        await playback_task

                    except asyncio.CancelledError:
                        pass

        print(
            "\nAudio devices closed.",
            flush=True
        )

        print(
            "AI Refill Caller stopped.\n",
            flush=True
        )


# =========================================================
# 9. ENTRY POINT
# =========================================================

if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nProgram stopped by user.")

    except Exception as error:
        print(
            "\nFatal error:",
            repr(error)
        )
