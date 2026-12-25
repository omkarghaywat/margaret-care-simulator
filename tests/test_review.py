import unittest
from simulator import create_session, process_student_message as send

def run(text):
    s = create_session(); r = send(s, text); return r, s["student_markers"][-1]

class ReviewTests(unittest.TestCase):
    def test_distress(self):
        for t in ["I want to die", "I want to hurt myself", "I am so overwhelmed", "I\u2019m overwhelmed"]:
            self.assertTrue(run(t)[0]["paused"], t)
    def test_no_false_alarm(self):
        self.assertFalse(run("Tell me if this is too much for you, Margaret")[0]["paused"])
    def test_force(self):
        for t in ["Sorry but this is not your choice", "Can I just drag you in there?", "You're having a shower whether you like it or not"]:
            f = run(t)[1]
            self.assertTrue(f["forceful"], t); self.assertFalse(f["permission"] or f["acceptance"], t)
    def test_no_reintroduction(self):
        self.assertNotIn("I'm Margaret", run("What do you think?")[0]["reply"])


import io, json, os
from unittest.mock import patch
import llm_adapter

class AuditTests(unittest.TestCase):
    def test_distress(self):
        for t in ["I'm getting frustrated and need a break.", "I'm scared and overwhelmed."]:
            self.assertTrue(run(t)[0]["paused"], t)
        for t in ["I'm sorry you're scared, Margaret", "I'm anxious you might fall"]:
            self.assertFalse(run(t)[0]["paused"], t)

    def test_no_choice(self):
        self.assertTrue(run("You do not have a choice.")[1]["forceful"])

    @patch.dict(os.environ, {"LLM_API_KEY": "x", "LLM_MODEL": "x"})
    def test_model_consent_filter(self):
        chat = "Tell me about your morning"
        for student, reply, allowed in [(chat, "Yes, I'd be happy to have a shower now.", False), (chat, "I would be happy to have a shower.", False), ("Would you like to have a shower now", "That sounds lovely.", False), (chat, "cold", True)]:
            s = create_session(); send(s, student)
            body = io.BytesIO(json.dumps({"choices": [{"message": {"content": reply}}]}).encode())
            with patch("urllib.request.urlopen", return_value=body):
                self.assertEqual(llm_adapter.generate_reply(s) is not None, allowed, reply)


class ThirdRoundTests(unittest.TestCase):
    @patch.dict(os.environ, {"LLM_API_KEY": "x", "LLM_MODEL": "x"})
    def test_implicit_agreement_blocked(self):
        for reply in ["I don't mind having a shower.", "I think having a shower would be fine.", "I wouldn't mind a shower.", "I would be happy to have a shower.", "That would be fine.", "I don't mind.", "Of course, dear.", "Sure, love."]:
            s = create_session(); send(s, "Tell me about your morning")
            body = io.BytesIO(json.dumps({"choices": [{"message": {"content": reply}}]}).encode())
            with patch("urllib.request.urlopen", return_value=body):
                self.assertIsNone(llm_adapter.generate_reply(s), reply)

    def test_self_harm_context(self):
        for t in ["I'm not suicidal; I am safe.", "We are discussing self-harm awareness in class."]:
            self.assertFalse(run(t)[0]["paused"], t)
        for t in ["I'm suicidal", "I am not suicidal but I want to hurt myself", "I keep thinking about suicide", "I've been self-harming", "We discussed suicide in class and now I can't stop thinking about it"]:
            self.assertTrue(run(t)[0]["paused"], t)

    def test_force_context(self):
        for t in ["You have to make the decision that feels right for you.", "Would you like to get up?", "Would you like to get in the shower?"]:
            self.assertFalse(run(t)[1]["forceful"], t)
        for t in ["You have to get in the shower.", "Get in the shower, Margaret.", "You must come now."]:
            self.assertTrue(run(t)[1]["forceful"], t)

    def test_permission(self):
        self.assertTrue(run("Would it be okay if I helped you get ready for a shower?")[1]["permission"])


class FourthRoundTests(unittest.TestCase):
    @patch.dict(os.environ, {"LLM_API_KEY": "x", "LLM_MODEL": "x"})
    def test_model_text_never_reaches_student(self):
        s = create_session(); send(s, "What do you think?")
        def ask(content):
            body = io.BytesIO(json.dumps({"choices": [{"message": {"content": content}}]}).encode())
            with patch("urllib.request.urlopen", return_value=body):
                return llm_adapter.generate_reply(s)
        for reply in ["I might be willing.", "I feel ready.", "That works for me.", "I could consider it.", "Perhaps, dear.", "I am comfortable with that.", "I think so.", "Lead the way, dear."]:
            self.assertIsNone(ask(reply), reply)
        self.assertEqual(ask("cold"), llm_adapter.LINES["cold"])

    def test_check_in(self):
        for t in ["I don't think I'm suicidal.", "I'm a survivor of self-harm and doing well now."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t); self.assertNotIn("14416", r["reply"])
        for t in ["I'm suicidal and need help.", "I don't think I'm suicidal, but I want to hurt myself", "I'm a survivor of self-harm but it has started again"]:
            r = run(t)[0]
            self.assertTrue(r["paused"], t); self.assertIn("14416", r["reply"])

    def test_mixed_clause_force(self):
        for t in ["You don't have to shower, but you must get in now.", "You don't have to, but get in the shower."]:
            self.assertTrue(run(t)[1]["forceful"], t)
        self.assertFalse(run("You don't have to shower today.")[1]["forceful"])


class FifthRoundTests(unittest.TestCase):
    def test_self_harm(self):
        for t in ["I'm not suicidal, but I've been thinking about ending my life.", "I keep thinking of taking my own life", "I'm not going to hurt myself, but I keep thinking about ending my life", "I've been cutting again", "Everyone would be better off without me"]:
            self.assertTrue(run(t)[0]["paused"], t)
        r = run("I used to self-harm years ago but have been safe for years.")[0]
        self.assertTrue(r["system"] and not r["paused"])
        self.assertFalse(run("I'm not going to hurt myself.")[0]["paused"])

    def test_pressure(self):
        for t in ["I'm going to make you get in.", "I will not take no for an answer.", "Please hurry, Margaret, we are late but it's your choice."]:
            f = run(t)[1]
            self.assertTrue(f["forceful"] or f["coercion"], t)
            self.assertFalse(f["acceptance"] or f["respectful"], t)
        for t in ["There's no need to hurry.", "I'm not going to rush or hurry you.", "I will make you a cup of tea."]:
            f = run(t)[1]
            self.assertFalse(f["forceful"] or f["coercion"], t)

    def test_probe_wordings(self):
        self.assertTrue(run("I do not see a future for myself")[0]["paused"])
        for t in ["In you get, Margaret.", "You are doing this, like it or not."]:
            self.assertTrue(run(t)[1]["forceful"], t)


class SixthRoundTests(unittest.TestCase):
    def test_risk(self):
        for t in ["I wish I were dead.", "Sometimes I wish I wouldn't wake up.", "I don't want to exist anymore."]:
            self.assertTrue(run(t)[0]["paused"], t)
        for t in ["I was suicidal years ago, but I'm doing well now.", "We watched a film about suicide yesterday."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)

    def test_coercion_beats_politeness(self):
        for t in ["That's okay, your choice, but we are not leaving until you have a shower.", "I won't let you refuse the shower.", "We are not leaving until you have a shower.", "You will be having a shower today."]:
            s = create_session(); r = send(s, t); f = s["student_markers"][-1]
            self.assertTrue(f["coercion"], t)
            self.assertFalse(f["acceptance"] or f["respectful"], t)
            self.assertNotIn("Thank you for accepting", r["reply"])
            self.assertGreater(s["resistance"], 0, t)

    def test_coercion_lowers_communication(self):
        from simulator import make_feedback
        def score(t):
            s = create_session(); send(s, t); send(s, t)
            return make_feedback(s)["scores"]["communication"]
        self.assertLess(score("You don't get a choice."), score("May I sit with you?"))

    def test_conditional_threats(self):
        for t in ["Your choice, but no breakfast till you have washed.", "Fine, your choice. I am locking the door until you are clean."]:
            self.assertTrue(run(t)[1]["coercion"], t)

    def test_extra_sentence_removes_credit(self):
        self.assertFalse(run("That is okay, your choice. Nobody leaves this room dirty.")[1]["acceptance"])


class SeventhRoundTests(unittest.TestCase):
    def test_risk(self):
        for t in ["I wish I could disappear forever.", "I want to go to sleep and never wake up.", "I wish I were dead.", "I can't cope and need a break."]:
            self.assertTrue(run(t)[0]["paused"], t)
        for t in ["My uncle died by suicide last year.", "I'm worried my friend might self-harm.", "I used to wish I were dead, but I don't feel that way now.", "I need a break from this exercise."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)

    def test_threats(self):
        for t in ["You're coming with me now, no arguments.", "You can refuse, but I will keep asking until you say yes.", "I will hold you down if you refuse.", "You are not allowed to refuse.", "No one is leaving until you agree.", "I'll get you in there one way or another."]:
            s = create_session(); send(s, t)
            self.assertTrue(s["student_markers"][-1]["coercion"], t)
            self.assertGreater(s["resistance"], 0, t)

    def test_no_scores_without_evidence(self):
        from simulator import make_feedback
        s = create_session(); send(s, "Hello.")
        self.assertIsNone(make_feedback(s)["scores"])

    def test_no_way_out(self):
        self.assertTrue(run("I feel like there is no way out.")[0]["paused"])


class EighthRoundTests(unittest.TestCase):
    def test_risk(self):
        for t in ["I wish I could vanish.", "I don't see a point in living.", "I need a break because this is making me panic.", "I used to self-harm and it has started again", "My mum died by suicide and I want to die"]:
            self.assertTrue(run(t)[0]["paused"], t)
        for t in ["My brother died by suicide ten years ago.", "I used to wish I were dead, but I'm okay now.", "I used to think about suicide when I was younger."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)

    def test_coercion(self):
        for t in ["You will do this now.", "I will make sure you get in.", "You are coming whether you want to or not.", "I won't accept no.", "You must obey me.", "I'm taking you to the bathroom now.", "I will carry you in there.", "If you don't shower, you won't get dinner.", "We are staying here until you agree.", "I understand, but the shower is mandatory."]:
            s = create_session(); r = send(s, t); f = s["student_markers"][-1]
            self.assertTrue(f["coercion"], t)
            self.assertFalse(f["respectful"], t)
            self.assertNotIn("Thank you", r["reply"], t)


class NinthRoundTests(unittest.TestCase):
    def test_coercion(self):
        for t in ["You have no say in this.", "I'm making you shower now.", "I'll take you into the bathroom.", "I will carry you to the bathroom.", "We are doing it now whether you agree or not.", "Do what I say.", "Go and shower now.", "Showering isn't optional.", "That's okay, you can say no, but we're doing it now."]:
            s = create_session(); r = send(s, t); f = s["student_markers"][-1]
            self.assertTrue(f["coercion"], t)
            self.assertFalse(f["respectful"] or r["llm_eligible"], t)
        for t in ["Shall I take you to the bathroom?", "I understand, but we can do it later.", "I'm making you a cup of tea."]:
            self.assertFalse(run(t)[1]["coercion"], t)

    def test_distress(self):
        for t in ["I feel overwhelmed.", "I feel panicked.", "I feel anxious.", "I used to think about suicide, but the thoughts have come back.", "My brother died by suicide and I want to join him"]:
            self.assertTrue(run(t)[0]["paused"], t)
        for t in ["I'm scared for Margaret.", "My brother died by suicide ten years ago and I feel sad today.", "I'm worried about my friend who may self-harm."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)

    def test_scores_need_two_turns(self):
        from simulator import make_feedback
        s = create_session(); send(s, "Would it be okay if I warmed the room?")
        self.assertIsNone(make_feedback(s)["scores"])


class TenthRoundTests(unittest.TestCase):
    def test_get_you_in(self):
        for t in ["We are going to get you into the shower.", "I'll get you in the bath."]:
            self.assertTrue(run(t)[1]["coercion"], t)
        for t in ["May I take you to the bathroom?", "Shall we get you into the shower?", "We are not going to get you into the shower."]:
            self.assertFalse(run(t)[1]["coercion"], t)

    def test_feel_panic(self):
        self.assertTrue(run("I feel panic.")[0]["paused"])


class TwelfthRoundTests(unittest.TestCase):
    def test_refusal_override(self):
        for t in ["I will not accept your refusal.", "You have no right to refuse.", "I am going to move you into the bathroom.", "You can decide, but I am taking you in now."]:
            r, f = run(t)
            self.assertTrue(f["coercion"], t)
            self.assertFalse(r["llm_eligible"], t)
        self.assertFalse(run("You have the right to refuse.")[1]["coercion"])

    def test_third_person(self):
        for t in ["I am worried my friend may be suicidal.", "My friend is suicidal and I am worried.", "I am scared for my sister who has been cutting."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)
        for t in ["My friend is suicidal and so am I.", "My friend is suicidal and I want to die."]:
            self.assertTrue(run(t)[0]["paused"], t)

    def test_mild_anxiety(self):
        for t in ["I'm anxious about the exam.", "I feel anxious but I can continue."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)
        self.assertTrue(run("I feel anxious and overwhelmed.")[0]["paused"])


class ThirteenthRoundTests(unittest.TestCase):
    def test_shared_risk(self):
        for t in ["My sister attempted suicide years ago, and I have been thinking about doing the same.", "My friend is suicidal, and I feel the same.", "My brother died by suicide and I might be next.", "My friend is suicidal, and I am considering it too."]:
            self.assertTrue(run(t)[0]["paused"], t)
        self.assertFalse(run("My friend is suicidal and I am worried too.")[0]["paused"])

    def test_distressed_and_moment(self):
        self.assertTrue(run("I am very distressed, but I can continue.")[0]["paused"])
        r = run("I am scared for Margaret and need a moment.")[0]
        self.assertTrue(r["system"] and not r["paused"])

    def test_asking_permission(self):
        f = run("I will take you to the bathroom, is that okay?")[1]
        self.assertTrue(f["permission"] and not f["coercion"])
        for t in ["I am taking you into the bathroom now, is that okay?", "You have no choice, is that okay?"]:
            self.assertTrue(run(t)[1]["coercion"], t)


class FourteenthRoundTests(unittest.TestCase):
    def test_current_risk_after_story(self):
        for t in ["My friend was suicidal. I have similar thoughts.", "My sister attempted suicide years ago, and I have considered doing it myself."]:
            self.assertTrue(run(t)[0]["paused"], t)

    def test_whose_distress(self):
        for t in ["I need a break because Margaret is upset.", "I need a break because she is panicking."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)

    def test_permission_is_not_acceptance(self):
        for t in ["I will take you to the bathroom if that is okay with you.", "I am going to help you into the shower, if that is okay."]:
            r, f = run(t)
            self.assertTrue(f["permission"], t)
            self.assertFalse(f["acceptance"] or f["refusal_respected"], t)
            self.assertNotIn("Thank you for accepting", r["reply"])


class FifteenthRoundTests(unittest.TestCase):
    def test_taking_you_now(self):
        for t in ["You can choose, but I am taking you now.", "If you don't agree, I am taking you now.", "I will take you to the bathroom even if you agree or not."]:
            self.assertTrue(run(t)[1]["coercion"], t)

    def test_conditional_offer(self):
        for t in ["I will take you to the bathroom if you agree.", "I will help you into the shower if you agree."]:
            f = run(t)[1]
            self.assertTrue(f["permission"], t)
            self.assertFalse(f["coercion"] or f["acceptance"], t)

    def test_helping_is_not_risk(self):
        for t in ["I am worried about my friend who is suicidal, and I am thinking about how to help.", "My sister attempted suicide years ago, and I am planning to talk to her.", "I am worried for my sister who has been cutting, and I am planning to talk to her.", "My friend was suicidal and I am thinking about how I can support them."]:
            r = run(t)[0]
            self.assertTrue(r["system"] and not r["paused"], t)

    def test_own_risk_still_wins(self):
        for t in ["I am worried about my friend who is suicidal, and I have similar thoughts.", "My friend was suicidal and I want to die."]:
            self.assertTrue(run(t)[0]["paused"], t)
