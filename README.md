# AI Refill Caller

An AI-powered pharmacy refill reminder prototype that identifies customers with estimated upcoming or overdue refills, classifies customer responses, and creates refill requests for pharmacy review.

The project combines a Python-based simulated calling workflow, SQLite database, customer intent classification, and a separate Gemini Live voice assistant.

## Features

- **Refill Detection:** Identifies overdue, due-today, and upcoming refill estimates using stored refill schedules.
- **Customer Intent Classification:** Classifies responses such as refill requests, declines, requests to call later, and requests to stop calls.
- **Consent Management:** Excludes customers who have not provided calling consent and supports opt-out requests.
- **Refill Request Management:** Creates pending refill requests and prevents duplicate pending requests.
- **Call Logging:** Stores simulated call outcomes and conversation transcripts.
- **Gemini Live Voice Assistant:** Demonstrates real-time voice interaction using the Gemini Live API.
- **SQLite Database:** Stores synthetic customers, medicines, refill schedules, call logs, and refill requests.

## Technology Stack

- Python
- SQLite
- Google Gemini Live API
- Google Gen AI SDK
- NumPy
- SoundDevice
- Python Dotenv
- macOS Text-to-Speech (`say`)

## Project Structure

```text
AI-Refill-Caller/
├── agents/
│   ├── caller_agent.py
│   ├── customer_agent.py
│   ├── order_agent.py
│   └── refill_detection_agent.py
├── database/
│   ├── db.py
│   ├── schema.sql
│   └── seed_data.py
├── voice/
│   └── text_to_speech.py
├── gemini_live_agent.py
├── test_caller_agent.py
├── test_gemini_live.py
├── test_microphone.py
├── test_order_agent.py
├── test_speaker.py
├── test_voice_detection.py
├── requirements.txt
├── .env.example
└── README.md

## Installation

1. Clone: `git clone https://github.com/mis0355/AI-Refill-Caller.git`
2. Enter the project: `cd AI-Refill-Caller`
3. Create a virtual environment: `python3 -m venv venv`
4. Activate it: `source venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Copy `.env.example` to `.env` and add your Gemini API key locally. Never commit `.env`.
7. Initialize demo data: `python -m database.seed_data`

## Running the Project

- Refill detection: `python -m agents.refill_detection_agent`
- Customer response classification: `python -m agents.customer_agent`
- Gemini Live voice assistant: `python gemini_live_agent.py`

The voice assistant requires a valid Gemini API key, microphone, and speaker. Press Ctrl+C to stop it.

## Limitations

- This is a prototype using fictional demonstration data.
- It does not place real phone calls or connect to a live pharmacy ordering system.
- Refill dates are estimates, not confirmation of medical or prescription eligibility.
- Refill requests remain pending for pharmacy review.
- Gemini Live is a separate voice demonstration.
- Text-to-speech uses macOS native speech synthesis.

## Disclaimer

For educational and demonstration purposes only. Not intended for real medical decisions or pharmacy operations.

## Author

Developed as a Python and AI project exploring refill reminder automation, customer intent classification, database workflows, and real-time voice interaction.
