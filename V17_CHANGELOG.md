# V17 change log

## Fixes from the V16 audit

### Multi-turn risk references
- Expanded the one-turn contextual follow-up patterns to recognise “I might do it too”, “I feel the same”, “I've been thinking about that too”, and “I have those thoughts too”.
- These phrases trigger self-harm escalation only when the immediately preceding student turn explicitly introduced another person's suicide/self-harm risk.
- The context still expires after one unrelated student turn; the same phrases do not independently trigger escalation without that context.

### Coercion and refusal overrides
- Added refusal-overriding constructions including “we will do it even if you do not want to”, “we will do it anyway”, “I will proceed regardless of your answer”, and “you can refuse, but I will do it anyway”.
- All of these flow through the existing shared coercion flag. That same decision increases Margaret's resistance, clears positive communication/consent markers, blocks optional AI selection, and reduces communication, consent and dignity feedback.

## Verification
- `python -m pytest -q`: 64 passed, 22 parameterised subcases passed.
- `python -m unittest discover -s tests -v`: 64 passed.
- Python compilation: passed.
- JavaScript syntax check: passed.
- FastAPI test-client smoke test: health endpoint, multi-turn escalation, coercion response and AI eligibility passed.
