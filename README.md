# Margaret — Care Conversation Simulator

A runnable browser prototype for practising respectful communication with Margaret, a fictional 82-year-old resident who is reluctant to have a shower.

## What works

- **Voice input:** microphone speech recognition through the browser's Web Speech API (Chrome/Edge desktop are recommended). The transcript builder retains earlier final speech segments while the browser reports later segments; a student can review the full transcript before sending it.
- **Voice output:** Margaret's replies are spoken with browser text-to-speech. Voice replies can be switched off, and every reply has a replay control.
- **Conversation continuity:** the backend keeps an in-memory transcript and remembers resident concerns and student commitments, including a warm room and warm water, a towel ready before deciding, privacy, safe movement, one-step explanations, sink-wash alternatives, and Margaret's continued hesitation. Recall questions return these details without treating preparation as consent.
- **Different reactions:** forceful or coercive language—including the speech-to-text variants in the demo transcript such as “donequickly”, “qucikly”, and “corporate” for “cooperate”—increases Margaret's resistance. Patient, empathic language keeps the conversation open without automatically agreeing to a shower.
- **Distress escalation:** clear first-person distress immediately pauses the roleplay, steps out of Margaret's character, and directs the student to their trainer. Common transcript errors in “I'm getting overwhelmed; I don't know how to handle this anymore” are normalized for detection.
- **Contextual risk follow-ups:** when a student mentions another person's suicide/self-harm risk, short follow-ups such as “I might do it too” or “I feel the same” are interpreted against that immediately preceding context.
- **Refusal overrides:** statements such as “we will do it anyway” and “I will proceed regardless of your answer” are classified as coercion, increase Margaret's resistance, block optional AI selection, and reduce feedback scores.
- **End-of-session feedback:** finishing a session opens a report with separate communication, consent, and dignity reflections, plus strengths and areas to practise. The same three written reflections are provided even if a distress pause ends the practice early.
- **Privacy by default:** no database, analytics, cookies, or disk transcript. Session state exists in server memory only and is deleted when the session ends or the server stops.

## Run locally

Requires Python 3.10 or newer. On Windows, you can double-click `run_windows.bat`; it creates the virtual environment, installs dependencies, starts the server and opens the browser.

### Windows PowerShell

```powershell
cd path\to\margaret-care-simulator
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

### macOS / Linux

```bash
cd path/to/margaret-care-simulator
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open **http://127.0.0.1:8000** in Chrome or Edge. Allow microphone access when prompted. Text chat remains available if speech recognition is unsupported or microphone access is denied.

## AI mode (optional)

The project runs fully without an API key using a deterministic local conversation engine. An optional, experimental AI mode calls an OpenAI-compatible endpoint, but the model only picks one of seven pre-written lines and never writes Margaret's words. The application still applies local distress detection and blocks the model for forceful/coercive turns, explicit refusals, and turns that add or retrieve saved conversation details.

1. Copy `.env.example` to `.env`.
2. Set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` to credentials and a model supported by your provider.
3. Start the app. `main.py` loads `.env` automatically.

The same variables can be set in your operating system or deployment environment. Do not commit API keys or share `.env`. In optional AI mode, conversation text is sent to the configured provider; do not enter real student or resident information. If the provider is unavailable or returns anything other than a listed line, the application uses its local fallback.

## Project structure

```text
margaret-care-simulator/
├── main.py                  # FastAPI routes and in-memory session lifecycle
├── simulator.py             # Persona, memory, behaviour, escalation and feedback
├── llm_adapter.py           # Optional OpenAI-compatible LLM adapter
├── requirements.txt
├── .env.example
├── README.md
├── DESIGN_NOTE.md           # One-page assignment note
├── DEMO_SCRIPT.md           # Timed 3-minute recording plan
├── V18_CHANGELOG.md         # Earlier regression hardening notes
├── V19_CHANGELOG.md         # Previous memory, behaviour and feedback repairs
├── V20_CHANGELOG.md         # Transcript-driven memory and detection fixes
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
└── tests/
    ├── test_simulator.py
    ├── test_review.py
    ├── test_v16_regressions.py
    ├── test_v17_regressions.py
    ├── test_v18_regressions.py
    ├── test_v19_repairs.py
    └── test_v20_asr_regressions.py
```

## Test the core behaviours

```bash
python -m unittest discover -s tests -v
python -m pytest -q
```

## Important limitations

This is a training prototype, not a clinical product, care plan, or validated assessment. The default local engine uses transparent phrase/intent rules and cannot understand every possible utterance. The optional LLM improves conversational flexibility but can still make mistakes. Browser speech recognition and available voices vary by operating system, browser, language, and network conditions. The feedback scores are illustrative reflection prompts, not validated competency scores.

## Safety and consent design

The application never interprets politeness, persistence, or preparation as consent. Margaret's refusal is respected. Distress handling is a conservative phrase-based trigger and is not a substitute for human supervision. A trainer remains responsible for supporting a student and deciding whether training should resume.

AI mode (experimental, off by default): the model only picks among pre-written lines; it never writes Margaret's words.
