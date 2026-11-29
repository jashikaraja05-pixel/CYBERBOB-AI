# CYBERBOB AI
### Your Digital Safety Companion

Think before you click.

CYBERBOB AI is a multilingual, voice-first cybersecurity assistant that helps users assess suspicious messages, payment requests and URLs.

## Features
- Message analysis in English, Tamil and Hindi
- Browser-based voice input
- Rule-based scam indicator detection
- Suspicious URL extraction and warnings
- Risk classification: HIGH, MEDIUM, LOW and UNKNOWN
- Actionable safety recommendations
- Text-to-speech support when available in the browser

## Technology Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Python, FastAPI
- Voice: Browser Web Speech API
- Deployment: Docker and Docker Compose

## Run with Docker

Install Docker Desktop, then run:

    docker compose up --build

Open:

    http://localhost:3000

## Run Locally

Install dependencies:

    python -m pip install -r requirements.txt

Start the backend:

    python -m uvicorn main:app --reload

Open the frontend using a local server on port 5500.

## Important Limitations
- This prototype uses rule-based detection, not a trained AI model.
- HIGH, MEDIUM, LOW and UNKNOWN are preliminary assessments, not guarantees.
- LOW does not mean a sender or link is verified as genuine.
- Users must paste messages or describe suspicious interactions themselves.
- The browser application does not automatically read SMS or listen to phone calls.
- Voice features depend on browser and system language support.
- Always verify banking requests through official channels.

## Privacy and Security
The current prototype does not require paid API keys or external AI credentials.

## Project Purpose
To make digital safety guidance more accessible through multilingual and voice-first interaction.

---
CYBERBOB AI - Your safety comes first.
