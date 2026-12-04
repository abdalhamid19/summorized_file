import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import test_mistral_models as probe_script


def test_probe_continues_after_402_and_sends_once_per_model(tmp_path, monkeypatch):
    models = [
        {"id": f"chat-model-{number}", "capabilities": {"completion_chat": True}}
        for number in range(3)
    ]
    inventory = tmp_path / "models.json"
    inventory.write_text(json.dumps({"models": models}), encoding="utf-8")
    report = tmp_path / "results.md"
    monkeypatch.setattr(sys, "argv", ["test_mistral_models.py", "--input", str(inventory), "--output", str(report)])
    monkeypatch.setattr(probe_script, "load_keys", lambda: ["private-test-key"])
    calls = []

    def fake_request(path, key, payload):
        calls.append((path, payload["model"]))
        return {"status": 402, "body": {"message": "billing is unavailable"}}

    monkeypatch.setattr(probe_script, "api_request", fake_request)

    assert probe_script.main() == 0
    assert calls == [("/chat/completions", model["id"]) for model in models]
    content = report.read_text(encoding="utf-8")
    assert "عدد النماذج المختبرة: 3" in content
    assert content.count("فشل (HTTP 402)") == 3
    assert "private-test-key" not in content


def test_supported_capabilities_choose_matching_endpoints(monkeypatch):
    seen = []

    def fake_request(path, key, payload=None, **kwargs):
        seen.append((path, kwargs.get("file_part")))
        return {"status": 402, "body": {"message": "billing"}}

    monkeypatch.setattr(probe_script, "api_request", fake_request)
    probe_script.probe_for({"id": "moderator", "capabilities": {"moderation": True}}, "key", None)
    probe_script.probe_for({"id": "asr", "capabilities": {"audio_transcription": True}}, "key", None)
    assert seen[0][0] == "/moderations"
    assert seen[1][0] == "/audio/transcriptions"
    assert seen[1][1][0] == "probe.wav"
