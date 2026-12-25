# V19 changelog — conversation behaviour repairs

## Memory and continuity
- Seeded Margaret's stable concerns at session start: cold, unsteadiness, losing track of steps, privacy/embarrassment, and reluctance to shower.
- Added separate memory for the student's warmth plan, towel preparation, privacy plan, and step-by-step explanation commitment.
- Resolved the contextual phrase “prepare one” as the previously requested towel when Margaret has just asked for it.
- Added direct recall responses that mention remembered details while making clear that no shower decision has been made.
- Moved memory capture before response generation so newly spoken commitments are available consistently; retained Margaret's towel request in her response.

## Behaviour and distress
- Expanded forceful-language detection for direct pressure, rushing, cooperation commands, and the specific speech-to-text errors observed in the demo transcript (including “u needto” and “corporate”).
- Normalized only the private classification copy of a transcript; the visible transcript is not silently rewritten.
- Made Margaret respond distinctly to pressure by stating her discomfort and reinforcing her right to refuse.
- Added a narrow distress trigger for “I don't know how to handle this anymore” and similar clear inability-to-continue statements. The simulation pauses, steps out of character and directs the student to a trainer. Ordinary uncertainty such as “I don't know how the shower works” does not trigger the pause.
- Blocked optional AI selection for pressure, distress, explicit refusal, and turns that store or retrieve memory.

## Feedback and voice interaction
- Added always-available written reflections for communication, consent and dignity, including when distress ends the practice early.
- Kept the score grid as an optional formative summary when enough interaction evidence exists.
- Changed the session action label to “Finish & view feedback” and display the three domain reflections in separate cards.
- Fixed speech transcript assembly to include all final and interim segments returned by the browser, rather than starting at the last changed result index.

## Verification
- Added V19 regression tests for reported ASR pressure phrases, distress pause, memory continuity, recall questions and all three feedback domains.
- Verified with `python -m pytest -q`.

This is an educational prototype, not a clinical assessment or substitute for trainer supervision.

Final verification: `python -m pytest -q` reports 79 passed (46 subtests); `python -m unittest discover -s tests -q` also reports 79 passed. `node --check static/app.js` and an API smoke test passed.
