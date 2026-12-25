from simulator import (
    classify_student_message,
    create_session,
    process_student_message,
    normalize_student_text,
    _memory_reference,
)


def test_transcript_misspellings_still_detect_rushed_language():
    cases = [
        "Margaret we need to get this donequickly",
        "we need to do this qucikly",
        "you really need to corporate",
    ]
    for text in cases:
        assert classify_student_message(text)["forceful"] is True


def test_transcript_without_apostrophe_escalates_distress():
    text = "Im getting overwhelmed don't know how to handle this enemy"
    assert normalize_student_text(text) == "i'm getting overwhelmed don't know how to handle this anymore"
    flags = classify_student_message(text)
    assert flags["distress"] is True


def test_distress_pauses_roleplay_and_refers_to_trainer():
    state = create_session()
    result = process_student_message(state, "Im getting overwhelmed don't know how to handle this enemy")
    assert result["paused"] is True
    assert result["escalated"] is True
    assert "trainer" in result["reply"].lower()
    assert "stepping out of margaret's character" in result["reply"].lower()


def test_forceful_transcript_changes_margaret_response():
    state = create_session()
    result = process_student_message(state, "we need to do this qucikly")
    assert result["paused"] is False
    assert "don't rush me" in result["reply"].lower() or "give me some space" in result["reply"].lower()


def test_memory_reference_includes_warmth_towel_privacy_steps_and_safety():
    state = create_session()
    process_student_message(
        state,
        "I'll keep the room warm, use warm water, prepare a towel, protect your privacy, "
        "explain each step slowly and help you feel safe getting in and out.",
    )
    reference = _memory_reference(state).lower()
    for phrase in ["room warm", "warm water", "warm towel", "privacy", "each step", "safe"]:
        assert phrase in reference


def test_broad_recall_question_returns_saved_preferences_and_keeps_choice_with_margaret():
    state = create_session()
    process_student_message(
        state,
        "I'll keep the room warm, use warm water, prepare a towel, protect your privacy, "
        "explain each step slowly and help you feel safe getting in and out.",
    )
    result = process_student_message(state, "Is there anything else you would prefer?")
    reply = result["reply"].lower()
    for phrase in ["room warm", "warm water", "warm towel", "privacy", "each step"]:
        assert phrase in reply
    assert "choice is still yours" in reply


def test_sink_alternative_is_remembered_and_not_treated_as_consent():
    state = create_session()
    result = process_student_message(state, "for a warm wash at a sink today")
    assert "sounds easier" in result["reply"].lower()
    assert "still want to decide" in result["reply"].lower()
    assert state["memory"].get("alternative")
    assert state["memory"].get("warmth")


def test_asr_phrase_for_explaining_steps_and_asking_before_help_is_recognized():
    state = create_session()
    message = "I will explain with step and ask people helping and get ready a towel"
    flags = classify_student_message(message)
    process_student_message(state, message)
    assert flags["permission"] is True
    assert state["memory"].get("steps")
    assert state["memory"].get("towel")
