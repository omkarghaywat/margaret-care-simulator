# V20 change log

V20 addresses failures captured in the December 25 speech-to-text demo transcript.

## Behaviour and memory repairs

- Normalizes missing apostrophes (for example, `Im`), joined words (`donequickly`), common speech-recognition misspellings (`qucikly`), and the contextual `enemy` → `anymore` error in the phrase “handle this anymore”.
- Detects rushed/forceful phrases from the observed transcript, including “we need to get this done quickly”, “we need to do this quickly”, and “you need to cooperate” when transcribed as “you need to corporate”.
- Detects first-person distress such as “I'm getting overwhelmed” even when the rest of the utterance is garbled; it pauses roleplay, leaves Margaret's character, and refers the learner to a trainer. Existing third-person concern safeguards remain covered by regression tests.
- Unifies current and legacy memory keys so warmth, towel preparation, privacy, step-by-step support, steadiness concerns, a sink-wash alternative, and Margaret's right to decide are recalled consistently.
- Recognizes informal speech such as “explain with step”, “ask people helping”, and “warm wash at a sink”.
- Gives a distinct response to a sink-wash alternative while clearly stating that Margaret has not yet agreed to personal care.
- Keeps routine memory reminders short; direct recall questions return the more complete memory summary.
- Preserves the end-session feedback categories: communication, consent, and dignity. A paused session can still be ended to show the feedback report.

## Validation

- `python -m py_compile simulator.py`
- `PYTHONPATH=. pytest -q`: **87 passed, 46 subtests passed**.
- Exact transcript replay: all three rushed variants are detected; the distressed utterance pauses the simulation and returns an out-of-character trainer referral.

Browser microphone accuracy remains dependent on the user's browser, operating system, microphone, and speech-recognition service.
