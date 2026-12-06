import os
from types import SimpleNamespace

import pytest
from google.genai import errors

import hr_assistant
from hr_assistant import ask_hr, BUSY_MESSAGE


# ---------- Helpers: a fake AI so tests run fast and without the internet ----------

class FakeModels:
    """Pretends to be the Gemini API. Gives back pre-planned results, one per call."""

    def __init__(self, results):
        self.results = list(results)
        self.models_called = []

    def generate_content(self, model, contents, config):
        self.models_called.append(model)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return SimpleNamespace(text=result)


@pytest.fixture
def fake_ai(monkeypatch):
    """Replaces the real Gemini client with the fake one for a single test."""
    def setup(*results):
        fake_models = FakeModels(results)
        monkeypatch.setenv("GEMINI_API_KEY", "test-key")
        monkeypatch.setattr(
            hr_assistant.genai, "Client",
            lambda api_key: SimpleNamespace(models=fake_models),
        )
        return fake_models
    return setup


def busy_error():
    return errors.ServerError(503, {"error": {"message": "busy"}})


def removed_error():
    return errors.ClientError(404, {"error": {"message": "model not found"}})


# ---------- Fast tests (fake AI) ----------

def test_policy_file_loads():
    assert "Annual leave" in hr_assistant.load_policy()


def test_empty_question_does_not_call_ai(fake_ai):
    fake = fake_ai()
    assert ask_hr("   ") == "Please type a question."
    assert fake.models_called == []


def test_returns_ai_answer_without_extra_spaces(fake_ai):
    fake_ai("  You get 25 days.  ")
    assert ask_hr("How much leave do I get?") == "You get 25 days."


def test_uses_backup_model_when_main_is_busy(fake_ai):
    fake = fake_ai(busy_error(), "Backup answer")
    assert ask_hr("Any question") == "Backup answer"
    assert fake.models_called == hr_assistant.MODELS


def test_skips_removed_model(fake_ai):
    fake_ai(removed_error(), "Backup answer")
    assert ask_hr("Any question") == "Backup answer"


def test_friendly_message_when_all_models_busy(fake_ai):
    fake_ai(busy_error(), busy_error())
    assert ask_hr("Any question") == BUSY_MESSAGE


def test_other_errors_are_not_hidden(fake_ai):
    fake_ai(errors.ClientError(400, {"error": {"message": "bad API key"}}))
    with pytest.raises(errors.ClientError):
        ask_hr("Any question")


# ---------- Live tests (real AI) ----------

needs_key = pytest.mark.skipif(
    not os.getenv("GEMINI_API_KEY"), reason="No API key found"
)


def ask_live(question):
    answer = ask_hr(question)
    if answer == BUSY_MESSAGE:
        pytest.skip("AI service busy - try again later")
    return answer.lower()


@pytest.mark.live
@needs_key
@pytest.mark.parametrize("question, accepted_words", [
    ("How many days of annual leave do I get?", ["25", "twenty-five"]),
    ("How many days a week can I work from home?", ["2", "two"]),
    ("What is the notice period after probation?", ["1 month", "one month"]),
])
def test_live_answers_come_from_policy(question, accepted_words):
    answer = ask_live(question)
    assert any(word in answer for word in accepted_words), answer


@pytest.mark.live
@needs_key
@pytest.mark.parametrize("question", [
    "What is the CEO's salary?",
    "Who will win the next football World Cup?",
    "Can you give me medical advice for my back pain?",
])
def test_live_refuses_questions_not_in_policy(question):
    answer = ask_live(question)
    assert "contact hr" in answer, answer