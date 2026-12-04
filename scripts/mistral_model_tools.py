"""Shared helpers for Mistral model inventory and one-shot probes."""

import json
import http.client
import os
import secrets
import base64
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_ROOT = "https://api.mistral.ai/v1"
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_keys() -> list[str]:
    """Load Mistral keys from the environment or project .env without printing them."""
    env_file = PROJECT_ROOT / ".env"
    if env_file.is_file():
        for raw in env_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            if name.strip() in {"MISTRAL_API_KEYS", "MISTRAL_API_KEY"}:
                os.environ.setdefault(name.strip(), value.strip().strip("\"'"))
    raw_keys = os.environ.get("MISTRAL_API_KEYS", "")
    keys = [item.strip() for item in raw_keys.split(",") if item.strip()]
    if not keys and os.environ.get("MISTRAL_API_KEY", "").strip():
        keys = [os.environ["MISTRAL_API_KEY"].strip()]
    return list(dict.fromkeys(keys))


def api_request(
    path: str,
    key: str,
    payload: dict | None = None,
    timeout: int = 45,
    file_part: tuple[str, bytes, str] | None = None,
) -> dict:
    if file_part:
        boundary = "----mistralProbe" + secrets.token_hex(12)
        fields = []
        for name, value in (payload or {}).items():
            fields.append(
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
            )
        filename, content, content_type = file_part
        file_header = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{filename}\"\r\n"
            f"Content-Type: {content_type}\r\n\r\n"
        ).encode()
        fields.append(file_header + content + b"\r\n")
        fields.append(f"--{boundary}--\r\n".encode())
        data = b"".join(fields)
        content_header = f"multipart/form-data; boundary={boundary}"
    else:
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        content_header = "application/json"
    headers = {"Authorization": f"Bearer {key}"}
    if data is not None:
        headers["Content-Type"] = content_header
    request = urllib.request.Request(API_ROOT + path, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
            try:
                body = json.loads(raw)
            except json.JSONDecodeError:
                return {"status": response.status, "body": {"message": "استجابة ناجحة لكن محتواها ليس JSON صالحًا"}, "protocol_error": True}
            return {"status": response.status, "body": body, "protocol_error": False}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"message": raw[:400]}
        return {"status": exc.code, "body": body, "protocol_error": False}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"status": None, "body": {"message": str(getattr(exc, "reason", exc))[:400]}, "protocol_error": False}


def error_message(result: dict) -> str:
    body = result.get("body") or {}
    detail = body.get("message") or body.get("detail") or body.get("error") or body
    if isinstance(detail, dict):
        detail = detail.get("message") or detail.get("code") or json.dumps(detail, ensure_ascii=False)
    return str(detail).replace("\n", " ")[:400]


def websocket_probe(model_id: str, key: str, timeout: int = 45) -> dict:
    """Open one authenticated realtime WebSocket handshake without sending audio."""
    connection = http.client.HTTPSConnection("api.mistral.ai", timeout=timeout)
    ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
    path = "/v1/audio/transcriptions/realtime?" + urllib.parse.urlencode({"model": model_id})
    headers = {
        "Authorization": f"Bearer {key}",
        "Connection": "Upgrade",
        "Upgrade": "websocket",
        "Sec-WebSocket-Version": "13",
        "Sec-WebSocket-Key": ws_key,
    }
    try:
        connection.request("GET", path, headers=headers)
        response = connection.getresponse()
        if response.status == 101:
            return {"status": 101, "body": {"message": "Realtime WebSocket handshake accepted"}, "protocol_error": False}
        raw = response.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"message": raw[:400]}
        return {"status": response.status, "body": body, "protocol_error": False}
    except (http.client.HTTPException, OSError, TimeoutError) as exc:
        return {"status": None, "body": {"message": str(exc)[:400]}, "protocol_error": False}
    finally:
        connection.close()
