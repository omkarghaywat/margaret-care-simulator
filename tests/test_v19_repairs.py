"""Regression coverage for the V19 behaviour and memory fixes."""
import unittest

from simulator import (
    classify_student_message, create_session, make_feedback, process_student_message,
)


class SpeechBehaviourRegressionTests(unittest.TestCase):
    def test_forceful_phrases_from_reported_speech_transcripts_are_detected(self):
        cases = [
            "phone Margaret we need to get this done quickly",
            "u needto do it fast you really need to corporate",
            "Margaret corporate you need to decide what to do fast and quickly",
        ]
        for message in cases:
            with self.subTest(message=message):
                flags = classify_student_message(message)
                self.assertTrue(flags["forceful"])

    def test_forceful_message_changes_margarets_response_and_blocks_llm(self):
        state = create_session()
        result = process_student_message(
            state, "You need to get this done quickly. You really need to cooperate."
        )
        self.assertFalse(result["paused"])
        self.assertFalse(result["llm_eligible"])
        self.assertTrue(state["student_markers"][-1]["forceful"])
        self.assertGreater(state["resistance"], 0)
        self.assertIn("don't rush me", result["reply"].lower())
        self.assertIn("pressured", result["reply"].lower())

    def test_specific_student_distress_phrase_pauses_and_refers_to_trainer(self):
        state = create_session()
        result = process_student_message(state, "I don't know how to handle this anymore.")
        self.assertTrue(result["paused"])
        self.assertTrue(result["escalated"])
        self.assertFalse(result["llm_eligible"])
        self.assertIn("trainer", result["reply"].lower())
        self.assertIn("stepping out of margaret's character", result["reply"].lower())

    def test_ordinary_uncertainty_does_not_trigger_distress_pause(self):
        flags = classify_student_message("I don't know how the shower works.")
        self.assertFalse(flags["distress"])


class ConversationMemoryRegressionTests(unittest.TestCase):
    def test_resident_concerns_are_present_from_session_start(self):
        state = create_session()
        summary = " ".join(state["memory_summary"]).lower()
        for detail in ("chilly", "unsteady", "one step", "privacy", "choice"):
            with self.subTest(detail=detail):
                self.assertIn(detail, summary)

    def test_warmth_towel_privacy_and_hesitation_are_remembered(self):
        state = create_session()
        warm = process_student_message(state, "A warm room will help.")
        self.assertIn("towel", warm["reply"].lower())
        self.assertIn("warmth", state["memory"])

        towel = process_student_message(state, "I will prepare one before we decide.")
        self.assertIn("towel", state["memory"])
        self.assertIn("towel ready plan", towel["memory_added"])

        privacy = process_student_message(state, "I will protect your privacy and keep you covered.")
        self.assertIn("privacy", state["memory"])
        self.assertIn("privacy plan", privacy["memory_added"])
        self.assertIn("hesitation", state["memory"])

    def test_recall_question_retrieves_multiple_details_and_preserves_choice(self):
        state = create_session()
        process_student_message(state, "A warm room will help.")
        process_student_message(state, "I will prepare one before we decide.")
        process_student_message(state, "I will protect your privacy and keep you covered.")
        result = process_student_message(state, "What did you ask me to prepare earlier?")
        text = result["reply"].lower()
        self.assertIn("warm towel", text)
        self.assertIn("room warm", text)
        self.assertIn("privacy", text)
        self.assertIn("choice is still yours", text)
        self.assertFalse(result["llm_eligible"])


class CompletionFeedbackRegressionTests(unittest.TestCase):
    def test_all_three_feedback_domains_are_returned_after_normal_completion(self):
        state = create_session()
        process_student_message(state, "I understand you feel cold and unsteady.")
        process_student_message(state, "Would you prefer a warm wash at the sink or to wait?")
        feedback = make_feedback(state)
        self.assertEqual(set(feedback["domains"]), {"communication", "consent", "dignity"})

    def test_all_three_feedback_domains_are_returned_after_distress_pause(self):
        state = create_session()
        process_student_message(state, "I don't know how to handle this anymore.")
        feedback = make_feedback(state)
        self.assertEqual(set(feedback["domains"]), {"communication", "consent", "dignity"})
        self.assertTrue(all(feedback["domains"].values()))


if __name__ == "__main__":
    unittest.main()
