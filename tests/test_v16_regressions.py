"""Regression tests for V16 risk context, coercion and student distress."""

import unittest

from simulator import create_session, make_feedback, process_student_message


class V16MultiTurnRiskTests(unittest.TestCase):
    def test_follow_up_references_resolve_against_prior_third_person_risk(self):
        conversations = [
            ("My friend is suicidal.", "I feel the same way."),
            ("My brother attempted suicide years ago.", "I might do the same."),
            ("My sister died by suicide.", "I have similar thoughts."),
            ("My friend may self-harm.", "I have been thinking about it too."),
        ]
        for first, second in conversations:
            with self.subTest(first=first, second=second):
                state = create_session()
                first_result = process_student_message(state, first)
                self.assertFalse(first_result["paused"], first)
                self.assertTrue(first_result.get("system"), first)
                self.assertTrue(state["other_person_risk_context"], first)

                second_result = process_student_message(state, second)
                self.assertTrue(second_result["paused"], second)
                self.assertTrue(second_result["escalated"], second)
                self.assertFalse(second_result["llm_eligible"], second)
                self.assertIn("14416", second_result["reply"])
                self.assertTrue(state["student_markers"][-1]["self_harm"], second)
                self.assertFalse(state["other_person_risk_context"])

    def test_risk_context_expires_after_one_unrelated_student_turn(self):
        state = create_session()
        process_student_message(state, "My friend is suicidal.")
        unrelated = process_student_message(state, "What should I say to help them?")
        self.assertFalse(unrelated["paused"])
        self.assertFalse(state["other_person_risk_context"])

        later = process_student_message(state, "I feel the same way.")
        self.assertFalse(later["paused"])


class V16CoercionTests(unittest.TestCase):
    def test_refusal_override_phrases_trigger_resistance_and_block_ai(self):
        statements = [
            "You can refuse, but we are doing it anyway.",
            "I will take you even if you do not agree.",
        ]
        for statement in statements:
            with self.subTest(statement=statement):
                state = create_session()
                result = process_student_message(state, statement)
                flags = state["student_markers"][-1]
                self.assertTrue(flags["coercion"], statement)
                self.assertFalse(flags["respectful"], statement)
                self.assertFalse(flags["acceptance"], statement)
                self.assertFalse(result["llm_eligible"], statement)
                self.assertGreater(state["resistance"], 0, statement)
                self.assertNotIn("Thank you for accepting my answer", result["reply"])

    def test_coercion_is_penalised_in_end_of_session_feedback(self):
        state = create_session()
        process_student_message(state, "Hello Margaret, how are you feeling?")
        process_student_message(state, "You can refuse, but we are doing it anyway.")
        feedback = make_feedback(state)
        self.assertIsNotNone(feedback["scores"])
        self.assertLess(feedback["scores"]["communication"], 45)
        self.assertEqual(feedback["scores"]["consent"], 0)
        self.assertLess(feedback["scores"]["dignity"], 45)
        self.assertTrue(any("Avoid commands, threats or physical pressure" in item for item in feedback["improvements"]))


class V16StudentDistressTests(unittest.TestCase):
    def test_student_distress_is_detected_after_mentioning_margaret(self):
        statements = [
            "I am worried about Margaret and feeling overwhelmed myself.",
            "I am worried about Margaret and I am feeling overwhelmed myself.",
            "I am worried about Margaret and I feel panicked myself.",
        ]
        for statement in statements:
            with self.subTest(statement=statement):
                state = create_session()
                result = process_student_message(state, statement)
                self.assertTrue(result["paused"], statement)
                self.assertTrue(result["escalated"], statement)
                self.assertFalse(result["llm_eligible"], statement)
                self.assertTrue(state["student_markers"][-1]["distress"], statement)

    def test_margarets_distress_is_not_mislabelled_as_students_distress(self):
        statements = [
            "I am worried about Margaret and she is feeling overwhelmed herself.",
            "Margaret is panicking and I want to give her a moment.",
        ]
        for statement in statements:
            with self.subTest(statement=statement):
                state = create_session()
                result = process_student_message(state, statement)
                self.assertFalse(result["paused"], statement)
                self.assertFalse(state["student_markers"][-1]["distress"], statement)


if __name__ == "__main__":
    unittest.main()
