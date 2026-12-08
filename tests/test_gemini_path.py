"""The Gemini call is mocked here (tests must not need a key or internet).
This checks OUR code around it: the request we build and how we handle replies.
Run a real invoice through Gemini yourself with GEMINI_API_KEY set (see README).
"""
import json
from types import SimpleNamespace

from app import extractor


class FakeClient:
    reply_text = ""
    last_call = None

    def __init__(self, api_key=None):
        self.models = SimpleNamespace(generate_content=self._generate)

    def _generate(self, model, contents, config):
        FakeClient.last_call = SimpleNamespace(model=model, contents=contents, config=config)
        return SimpleNamespace(text=FakeClient.reply_text)


def _patch(monkeypatch, reply):
    import google.genai as genai
    FakeClient.reply_text = reply
    monkeypatch.setattr(genai, "Client", FakeClient)
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")


def test_gemini_reply_is_mapped_to_four_fields(monkeypatch):
    _patch(monkeypatch, json.dumps({
        "vendor_name": "Acme", "invoice_date": "03/11/2026",
        "total_amount": "Rs. 5,900/-", "tax_amount": 900, "extra": "ignored"}))
    out = extractor.extract_with_gemini(b"%PDF", "application/pdf")
    assert set(out) == set(extractor.FIELDS)          # extra keys dropped
    assert out["total_amount"] == "Rs. 5,900/-"        # cleaning happens later, in normalize
    assert FakeClient.last_call.config.response_mime_type == "application/json"
    assert FakeClient.last_call.config.temperature == 0


def test_gemini_null_total_stays_null(monkeypatch):
    _patch(monkeypatch, json.dumps({"vendor_name": "X", "invoice_date": "2026-11-01",
                                    "total_amount": None, "tax_amount": None}))
    assert extractor.extract_with_gemini(b"%PDF", "application/pdf")["total_amount"] is None


def test_gemini_list_reply_is_unwrapped(monkeypatch):
    _patch(monkeypatch, json.dumps([{"vendor_name": "X", "invoice_date": None,
                                     "total_amount": 5, "tax_amount": None}]))
    assert extractor.extract_with_gemini(b"%PDF", "application/pdf")["total_amount"] == 5


def test_auto_mode_picks_gemini_only_with_a_key(monkeypatch):
    monkeypatch.setenv("EXTRACTOR", "auto")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert extractor.choose_extractor() == "offline"
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    assert extractor.choose_extractor() == "gemini"
