# V16 changes

This revision addresses the three findings from the V15 review.

## Multi-turn risk context

- The session remembers when the immediately preceding student turn explicitly mentioned another person's suicide or self-harm risk.
- A narrowly defined follow-up such as “I feel the same way”, “I might do the same”, “I have similar thoughts”, or “I have been thinking about it too” is resolved against that context.
- The reference expires after the next student message unless that message introduces a new third-person risk disclosure.
- A matched first-person follow-up pauses the roleplay, blocks optional AI selection, and directs the student to a trainer. The support contacts remain available for self-harm escalation.
- The context is in-memory session state only; it is not persisted to disk.

## Coercion handling

- “You can refuse, but we are doing it anyway” and “I will take you even if you do not agree” are classified as coercion.
- Coercive turns increase Margaret's resistance, block optional AI selection, remove positive communication/consent markers, and lower formative communication, consent and dignity feedback.

## Student distress

- First-person distress at the end of a sentence about Margaret is detected, including “I am worried about Margaret and feeling overwhelmed myself”.
- Margaret's own distress is not automatically treated as the student's distress.

## Verification

- Added regression tests for the four requested two-message risk conversations.
- Added a test confirming the short-lived risk context expires after one unrelated student turn.
- Added tests for both coercive phrases, their resistance/AI effects, and feedback penalties.
- Added tests for student-owned distress and Margaret-owned distress.
- Verified the multi-turn risk pause through the FastAPI test client.
