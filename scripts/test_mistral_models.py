"""Send exactly one minimal API probe per model and write a Markdown report."""

import argparse
import base64
import io
import json
import math
import struct
import wave
from datetime import datetime, timezone
from pathlib import Path

from mistral_model_tools import api_request, error_message, load_keys, websocket_probe

# Valid one-pixel PNG used only to make a minimal OCR capability request.
PIXEL_PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a4V8AAAAASUVORK5CYII="


def silent_wav() -> bytes:
    """Create a short, local WAV fixture for transcription-capable models."""
    output = io.BytesIO()
    with wave.open(output, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(struct.pack("<h", 0) * 16000)
    return output.getvalue()


def probe_for(model: dict, key: str, image_path: Path | None) -> tuple[str, dict]:
    model_id = model["id"]
    caps = model.get("capabilities") or {}
    if caps.get("ocr") or "ocr" in model_id.lower():
        raw_image = image_path.read_bytes() if image_path else base64.b64decode(PIXEL_PNG)
        encoded = base64.b64encode(raw_image).decode("ascii")
        mime = "image/jpeg" if image_path and image_path.suffix.lower() in {".jpg", ".jpeg"} else "image/png"
        document = {"type": "image_url", "image_url": f"data:{mime};base64,{encoded}"}
        return "ocr", api_request("/ocr", key, {"model": model_id, "document": document})
    if caps.get("completion_chat") or caps.get("vision") or caps.get("reasoning"):
        payload = {"model": model_id, "messages": [{"role": "user", "content": "Reply with OK."}], "max_tokens": 1}
        return "chat", api_request("/chat/completions", key, payload)
    if caps.get("embedding"):
        return "embedding", api_request("/embeddings", key, {"model": model_id, "input": ["probe"]})
    if caps.get("moderation"):
        return "moderations", api_request("/moderations", key, {"model": model_id, "input": ["probe"]})
    if caps.get("audio_speech"):
        payload = {"model": model_id, "input": "OK.", "voice_id": "gb_jane_neutral"}
        return "audio/speech", api_request("/audio/speech", key, payload)
    if caps.get("audio_transcription_realtime"):
        return "audio realtime (WebSocket handshake)", websocket_probe(model_id, key)
    if caps.get("audio_transcription"):
        audio = silent_wav()
        return "audio/transcriptions", api_request(
            "/audio/transcriptions",
            key,
            {"model": model_id, "language": "en"},
            file_part=("probe.wav", audio, "audio/wav"),
        )
    # Still send one request for models with an unrecognized/new capability,
    # so the report records what this account and endpoint actually return.
    payload = {"model": model_id, "messages": [{"role": "user", "content": "OK"}], "max_tokens": 1}
    return "chat (fallback)", api_request("/chat/completions", key, payload)


def succeeded(result: dict) -> bool:
    status = result.get("status")
    return (status == 101 or (status is not None and 200 <= status < 300)) and not result.get("protocol_error")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("reports/mistral_models.json"))
    parser.add_argument("--output", type=Path, default=Path("main_obsidian/تقارير OCR/تقرير اختبار نماذج Mistral.md"))
    parser.add_argument("--image", type=Path, help="صورة PNG/JPEG صغيرة لاختبار نماذج OCR؛ بدونه تُستخدم صورة اختبار 1×1")
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"ملف قائمة النماذج غير موجود: {args.input}; شغّل scripts/list_mistral_models.py أولًا")
    if args.image and not args.image.is_file():
        parser.error(f"ملف الاختبار غير موجود: {args.image}")
    if args.image and args.image.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        parser.error("--image يقبل PNG أو JPEG فقط")
    keys = load_keys()
    if not keys:
        parser.error("لم أجد MISTRAL_API_KEYS أو MISTRAL_API_KEY في البيئة أو ملف .env")
    models = json.loads(args.input.read_text(encoding="utf-8")).get("models", [])
    if not models:
        parser.error("قائمة النماذج فارغة")

    # One chosen valid key is used consistently. No retry means strictly one
    # request per model, including errors such as HTTP 402.
    key = keys[0]
    results = []
    for index, model in enumerate(models, start=1):
        try:
            endpoint, response = probe_for(model, key, args.image)
        except Exception as exc:  # Keep the audit moving after an unexpected per-model failure.
            endpoint = "probe"
            response = {"status": None, "body": {"message": str(exc)[:400]}, "protocol_error": False}
        results.append({"model": model, "endpoint": endpoint, **response})
        status = response["status"]
        label = "نجح" if succeeded(response) else "فشل"
        reason = "" if label == "نجح" else f" — {error_message(response)}"
        print(f"[{index}/{len(models)}] {model.get('id', 'unknown')}: {label} (HTTP {status}){reason}")

    successful = sum(succeeded(r) for r in results)
    lines = [
        "# تقرير اختبار نماذج Mistral",
        "",
        f"- وقت الفحص (UTC): {datetime.now(timezone.utc).isoformat()}",
        f"- عدد النماذج المختبرة: {len(results)}",
        f"- عدد الطلبات: {len(results)} (طلب واحد بالضبط لكل نموذج، من دون إعادة محاولة)",
        f"- نجح: {successful}؛ فشل: {len(results) - successful}",
        "- تُعرض أسماء النماذج ونتيجة الطلب فقط؛ لا تُحفظ مفاتيح API.",
        "- النجاح يثبت أن الطلب المحدود نجح في وقت الاختبار، ولا يثبت وجود حصة مجانية مستمرة.",
        "",
        "| # | النموذج | الواجهة المختبرة | الصلاحيات المعلنة | النتيجة | التفاصيل |",
        "|---:|---|---|---|---|---|",
    ]
    for index, item in enumerate(results, start=1):
        caps = item["model"].get("capabilities") or {}
        cap_names = ", ".join(name for name, enabled in caps.items() if enabled) or "غير معلنة"
        status = item["status"]
        passed = succeeded(item)
        result_label = "نجح" if passed else f"فشل (HTTP {status})"
        detail = "استجابة ناجحة" if passed else error_message(item)
        safe = lambda value: str(value).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {index} | `{safe(item['model'].get('id', 'unknown'))}` | {safe(item['endpoint'])} | {safe(cap_names)} | {result_label} | {safe(detail)} |")
    lines += ["", "## تفسير النتيجة", "", "يُعد النموذج قابلًا للاستخدام في هذا الحساب إذا كان طلبه المحدود ناجحًا. أخطاء المصادقة أو الميزانية أو عدم توافق الواجهة تخص كل نموذج وتظهر في صفه؛ استمر الاختبار لبقية النماذج مهما كانت النتيجة.", ""]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"اكتمل فحص {len(results)} نموذجًا؛ نجح {successful}. حُفظ التقرير في {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
