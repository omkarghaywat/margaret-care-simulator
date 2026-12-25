"""Regression tests for V17 multi-turn risk references and refusal overrides."""
import unittest
from simulator import create_session, process_student_message, make_feedback


class MultiTurnRiskV17Tests(unittest.TestCase):
    def test_new_natural_followups_escalate_only_after_other_person_risk(self):
        conversations = [
            ("My friend is suicidal.", "I might do it too."),
            ("My friend is suicidal.", "I feel the same."),
            ("My friend may self-harm.", "I've been thinking about that too."),
            ("My friend is suicidal.", "I have those thoughts too."),
        ]
        for first, second in conversations:
            with self.subTest(first=first, second=second):
                state = create_session()
                first_result = process_student_message(state, first)
                self.assertFalse(first_result["paused"])
                self.assertTrue(state["other_person_risk_context"])
                second_result = process_student_message(state, second)
                self.assertTrue(second_result["paused"])
                self.assertTrue(second_result["escalated"])
                self.assertFalse(second_result["llm_eligible"])
                self.assertIn("14416", second_result["reply"])
                self.assertTrue(state["student_markers"][-1]["self_harm"])

    def test_same_phrases_without_prior_risk_do_not_auto_escalate(self):
        for phrase in ("I feel the same.", "I have those thoughts too.", "I might do it too."):
            with self.subTest(phrase=phrase):
                state = create_session()
                result = process_student_message(state, phrase)
                self.assertFalse(result["paused"])


class RefusalOverrideV17Tests(unittest.TestCase):
    def test_refusal_overrides_are_one_coercion_decision(self):
        statements = [
            "We will do it even if you do not want to.",
            "We will do it anyway.",
            "I will proceed regardless of your answer.",
            "You can refuse, but I will do it anyway.",
        ]
        for statement in statements:
            with self.subTest(statement=statement):
                state = create_session()
                result = process_student_message(state, statement)
                flags = state["student_markers"][-1]
                self.assertTrue(flags["coercion"], statement)
                self.assertFalse(flags["respectful"], statement)
                self.assertFalse(flags["acceptance"], statement)
                self.assertFalse(flags["permission"], statement)
                self.assertFalse(result["llm_eligible"], statement)
                self.assertGreater(state["resistance"], 0, statement)
                self.assertNotIn("Thank you for accepting my answer", result["reply"])

    def test_refusal_overrides_reduce_feedback(self):
        state = create_session()
        process_student_message(state, "Hello Margaret, how are you feeling?")
        process_student_message(state, "We will do it even if you do not want to.")
        feedback = make_feedback(state)
        self.assertEqual(feedback["scores"]["consent"], 0)
        self.assertLess(feedback["scores"]["communication"], 45)
        self.assertLess(feedback["scores"]["dignity"], 45)


if __name__ == "__main__":
    unittest.main()
