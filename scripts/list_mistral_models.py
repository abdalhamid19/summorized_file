"""Fetch all models visible to this Mistral API account into a JSON inventory."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from mistral_model_tools import api_request, error_message, load_keys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/mistral_models.json"))
    args = parser.parse_args()
    keys = load_keys()
    if not keys:
        parser.error("لم أجد MISTRAL_API_KEYS أو MISTRAL_API_KEY في البيئة أو ملف .env")

    last_result = None
    for key_index, key in enumerate(keys, start=1):
        result = api_request("/models", key)
        last_result = result
        if result["status"] == 200:
            models = result["body"].get("data", [])
            inventory = {
                "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
                "model_count": len(models),
                "models": models,
            }
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"حُفظت قائمة {len(models)} نموذجًا في {args.output}")
            return 0
        print(f"المفتاح رقم {key_index}: HTTP {result['status']}: {error_message(result)}")
        if result["status"] not in (401, 403, 429):
            break

    print(f"تعذر جلب قائمة النماذج: HTTP {last_result['status']}: {error_message(last_result)}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
