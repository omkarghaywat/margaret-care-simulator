# V18 changelog — regression-hardened release

## V16 audit findings covered

The V17 scenario engine already contained the fixes for the reported V16 issues. V18 makes those exact examples explicit release-gate tests so they cannot silently regress.

### Multi-turn risk context
- Tests all four contextual follow-ups: “I might do it too”, “I feel the same”, “I've been thinking about that too”, and “I have those thoughts too”.
- Confirms each escalates only after the immediately preceding student turn introduced another person's suicide/self-harm risk.
- Confirms the same brief references do not automatically escalate without context and that context expires after one unrelated turn.

### Coercion and refusal overrides
- Tests “we will do it even if you do not want to”, “we will do it anyway”, “I will proceed regardless of your answer”, and “you can refuse, but I will do it anyway”.
- Confirms one coercion decision drives Margaret's resistance, removal of positive markers, optional-AI blocking, and feedback penalties.
- Adds negative controls to ensure conditional offers that genuinely depend on the resident's agreement are treated as permission-seeking, not coercion or acceptance.

## Verification
- Full pytest and unittest suites should both pass.
- Run from the project directory:
  - `python -m pytest -q`
  - `python -m unittest discover -s tests -v`

V18 is an educational prototype, not a clinical assessment or substitute for trainer supervision.
