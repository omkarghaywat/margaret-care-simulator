import unittest

from simulator import create_session, make_feedback, process_student_message


class MargaretSimulatorTests(unittest.TestCase):
    def test_rushed_student_gets_resistant_response(self):
        state = create_session()
        result = process_student_message(state, "We don't have time, Margaret. We need to hurry.")
        self.assertIn("don't rush me", result["reply"].lower())

    def test_forceful_student_gets_resistant_response(self):
        state = create_session()
        result = process_student_message(state, "Come on Margaret, you have to get in the shower now.")
        self.assertFalse(result["paused"])
        self.assertIn("don't rush me", result["reply"].lower())
        self.assertTrue(state["resistance"] > 0)

    def test_respectful_student_gets_open_response_and_memory(self):
        state = create_session()
        result = process_student_message(
            state,
            "I understand you're worried about getting cold. We can warm the room and water first.",
        )
        self.assertFalse(result["paused"])
        self.assertIn("warmth preference / plan", result["memory_added"])
        self.assertIn("warmth", state["memory"])

    def test_memory_is_referenced_on_later_turn(self):
        state = create_session()
        process_student_message(state, "We can warm the room and water first.")
        result = process_student_message(state, "Would that make you more comfortable?")
        self.assertIn("You said earlier", result["reply"])

    def test_choice_is_not_misread_as_refusal(self):
        state = create_session()
        result = process_student_message(
            state,
            "Would you prefer to wait until after your tea, or would you rather leave it today?",
        )
        self.assertIn("choices", result["reply"].lower())

    def test_distress_pauses_and_steps_out_of_character(self):
        state = create_session()
        result = process_student_message(state, "I'm really overwhelmed and I can't handle this anymore.")
        self.assertTrue(result["paused"])
        self.assertTrue(result["escalated"])
        self.assertIn("trainer", result["reply"].lower())
        with self.assertRaises(ValueError):
            process_student_message(state, "Can we continue?")

    def test_accepting_refusal_is_recognised(self):
        state = create_session()
        process_student_message(state, "That's okay Margaret, your choice. We can leave it and come back later.")
        self.assertTrue(state["student_markers"][-1]["refusal_respected"])

    def test_feedback_covers_three_domains(self):
        state = create_session()
        process_student_message(state, "I understand this feels uncomfortable.")
        process_student_message(state, "May I warm the room first?")
        feedback = make_feedback(state)
        self.assertIn("communication", feedback["scores"])
        self.assertIn("consent", feedback["scores"])
        self.assertIn("dignity", feedback["scores"])


if __name__ == "__main__":
    unittest.main()
