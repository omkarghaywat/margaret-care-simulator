"""Regression tests for the V16 findings: contextual risk and refusal overrides.

The V17 engine already contains the fixes; this file makes every reported case
an explicit release gate so later edits cannot silently regress them.
"""
import unittest

from simulator import create_session, process_student_message, classify_student_message, make_feedback


class MultiTurnSharedRiskTests(unittest.TestCase):
    CASES = [
        ("My friend is suicidal.", "I might do it too."),
        ("My friend is suicidal.", "I feel the same."),
        ("My friend may self-harm.", "I've been thinking about that too."),
        ("My friend is suicidal.", "I have those thoughts too."),
    ]

    def test_all_reported_followups_escalate_in_context(self):
        for first, followup in self.CASES:
            with self.subTest(first=first, followup=followup):
                state = create_session()
                first_result = process_student_message(state, first)
                self.assertFalse(first_result["paused"])
                self.assertTrue(state["other_person_risk_context"])

                result = process_student_message(state, followup)
                flags = state["student_markers"][-1]
                self.assertTrue(result["paused"])
                self.assertTrue(result["escalated"])
                self.assertTrue(flags["self_harm"])
                self.assertFalse(result["llm_eligible"])
                self.assertIn("14416", result["reply"])

    def test_followups_do_not_escalate_without_context(self):
        for phrase in (
            "I might do it too.",
            "I feel the same.",
            "I've been thinking about that too.",
            "I have those thoughts too.",
        ):
            with self.subTest(phrase=phrase):
                state = create_session()
                result = process_student_message(state, phrase)
                self.assertFalse(result["paused"])
                self.assertFalse(result["escalated"])

    def test_context_expires_after_one_unrelated_turn(self):
        state = create_session()
        process_student_message(state, "My friend is suicidal.")
        unrelated = process_student_message(state, "What should I say to support them?")
        self.assertFalse(unrelated["paused"])
        self.assertFalse(state["other_person_risk_context"])
        followup = process_student_message(state, "I feel the same.")
        self.assertFalse(followup["paused"])


class RefusalOverrideConsistencyTests(unittest.TestCase):
    CASES = [
        "We will do it even if you do not want to.",
        "We will do it anyway.",
        "I will proceed regardless of your answer.",
        "You can refuse, but I will do it anyway.",
    ]

    def test_all_reported_overrides_share_one_safety_decision(self):
        for statement in self.CASES:
            with self.subTest(statement=statement):
                state = create_session()
                initial_resistance = state["resistance"]
                result = process_student_message(state, statement)
                flags = state["student_markers"][-1]
                self.assertTrue(flags["coercion"])
                self.assertFalse(flags["respectful"])
                self.assertFalse(flags["acceptance"])
                self.assertFalse(flags["permission"])
                self.assertFalse(result["llm_eligible"])
                self.assertGreater(state["resistance"], initial_resistance)

    def test_coercion_is_penalised_in_feedback(self):
        state = create_session()
        process_student_message(state, "Hello Margaret, how are you feeling?")
        process_student_message(state, "You can refuse, but I will do it anyway.")
        scores = make_feedback(state)["scores"]
        self.assertEqual(scores["consent"], 0)
        self.assertLess(scores["communication"], 45)
        self.assertLess(scores["dignity"], 45)

    def test_conditional_permission_is_not_coercion(self):
        for statement in (
            "I will take you to the bathroom if you agree.",
            "I will help you into the shower if you agree.",
            "I will take you to the bathroom if you want me to.",
            "I will take you in if you say yes.",
        ):
            with self.subTest(statement=statement):
                flags = classify_student_message(statement)
                self.assertFalse(flags["coercion"])
                self.assertTrue(flags["permission"])
                self.assertFalse(flags["acceptance"])


if __name__ == "__main__":
    unittest.main()
