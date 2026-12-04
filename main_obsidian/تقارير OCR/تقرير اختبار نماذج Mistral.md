# تقرير اختبار نماذج Mistral

- وقت الفحص (UTC): 2026-12-04T09:02:20.948825+00:00
- عدد النماذج المختبرة: 51
- عدد الطلبات: 51 (طلب واحد بالضبط لكل نموذج، من دون إعادة محاولة)
- نجح: 0؛ فشل: 51
- تُعرض أسماء النماذج ونتيجة الطلب فقط؛ لا تُحفظ مفاتيح API.
- النجاح يثبت أن الطلب المحدود نجح في وقت الاختبار، ولا يثبت وجود حصة مجانية مستمرة.

| # | النموذج | الواجهة المختبرة | الصلاحيات المعلنة | النتيجة | التفاصيل |
|---:|---|---|---|---|---|
| 1 | `codestral-2508` | chat | completion_chat, function_calling, completion_fim | فشل (HTTP 402) | You need a subscription to access this API. |
| 2 | `codestral-latest` | chat | completion_chat, function_calling, completion_fim | فشل (HTTP 402) | You need a subscription to access this API. |
| 3 | `mistral-code-latest` | chat | completion_chat, function_calling, completion_fim | فشل (HTTP 402) | You need a subscription to access this API. |
| 4 | `mistral-code-fim-latest` | chat | completion_chat, function_calling, completion_fim | فشل (HTTP 402) | You need a subscription to access this API. |
| 5 | `ministral-14b-2512` | chat | completion_chat, function_calling, fine_tuning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 6 | `ministral-14b-latest` | chat | completion_chat, function_calling, fine_tuning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 7 | `ministral-3b-2512` | chat | completion_chat, function_calling, fine_tuning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 8 | `ministral-3b-latest` | chat | completion_chat, function_calling, fine_tuning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 9 | `ministral-8b-2512` | chat | completion_chat, function_calling, fine_tuning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 10 | `ministral-8b-latest` | chat | completion_chat, function_calling, fine_tuning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 11 | `mistral-medium-latest` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 12 | `mistral-medium` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 13 | `mistral-medium-3-5` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 14 | `mistral-medium-3.5` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 15 | `mistral-medium-3` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 16 | `mistral-medium-2604` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 17 | `mistral-vibe-cli-latest` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 18 | `mistral-vibe-cli-with-tools` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 19 | `magistral-medium-latest` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 20 | `mistral-small-2603` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 21 | `mistral-small-latest` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 22 | `mistral-vibe-cli-fast` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 23 | `magistral-small-latest` | chat | completion_chat, function_calling, reasoning, vision | فشل (HTTP 402) | You need a subscription to access this API. |
| 24 | `voxtral-small-2507` | chat | completion_chat, function_calling, audio | فشل (HTTP 402) | You need a subscription to access this API. |
| 25 | `voxtral-small-latest` | chat | completion_chat, function_calling, audio | فشل (HTTP 402) | You need a subscription to access this API. |
| 26 | `codestral-embed` | embedding | embedding | فشل (HTTP 402) | You need a subscription to access this API. |
| 27 | `codestral-embed-2505` | embedding | embedding | فشل (HTTP 402) | You need a subscription to access this API. |
| 28 | `mistral-embed-2312` | embedding | embedding | فشل (HTTP 402) | You need a subscription to access this API. |
| 29 | `mistral-embed` | embedding | embedding | فشل (HTTP 402) | You need a subscription to access this API. |
| 30 | `mistral-moderation-2603` | moderations | classification, moderation | فشل (HTTP 402) | You need a subscription to access this API. |
| 31 | `mistral-ocr-2512` | ocr | function_calling, vision, ocr | فشل (HTTP 402) | You need a subscription to access this API. |
| 32 | `mistral-ocr-3-0` | ocr | function_calling, vision, ocr | فشل (HTTP 402) | You need a subscription to access this API. |
| 33 | `mistral-ocr-3` | ocr | function_calling, vision, ocr | فشل (HTTP 402) | You need a subscription to access this API. |
| 34 | `mistral-ocr-latest` | ocr | function_calling, vision, ocr | فشل (HTTP 402) | You need a subscription to access this API. |
| 35 | `mistral-ocr-4` | ocr | function_calling, vision, ocr | فشل (HTTP 402) | You need a subscription to access this API. |
| 36 | `mistral-ocr-4-1` | ocr | function_calling, vision, ocr | فشل (HTTP 402) | You need a subscription to access this API. |
| 37 | `voxtral-mini-2602` | audio/transcriptions | audio_transcription | فشل (HTTP 402) | You need a subscription to access this API. |
| 38 | `voxtral-mini-latest` | audio/transcriptions | audio_transcription | فشل (HTTP 402) | You need a subscription to access this API. |
| 39 | `voxtral-mini-transcribe-3` | audio/transcriptions | audio_transcription | فشل (HTTP 402) | You need a subscription to access this API. |
| 40 | `voxtral-mini-transcribe-3-0` | audio/transcriptions | audio_transcription | فشل (HTTP 402) | You need a subscription to access this API. |
| 41 | `voxtral-mini-transcribe-realtime-2602` | audio realtime (WebSocket handshake) | audio_transcription_realtime | فشل (HTTP 402) | You need a subscription to access this API. |
| 42 | `voxtral-mini-realtime-2602` | audio realtime (WebSocket handshake) | audio_transcription_realtime | فشل (HTTP 402) | You need a subscription to access this API. |
| 43 | `voxtral-mini-realtime-latest` | audio realtime (WebSocket handshake) | audio_transcription_realtime | فشل (HTTP 402) | You need a subscription to access this API. |
| 44 | `voxtral-mini-transcribe-realtime-3` | audio realtime (WebSocket handshake) | audio_transcription_realtime | فشل (HTTP 402) | You need a subscription to access this API. |
| 45 | `voxtral-mini-transcribe-realtime-3-0` | audio realtime (WebSocket handshake) | audio_transcription_realtime | فشل (HTTP 402) | You need a subscription to access this API. |
| 46 | `voxtral-small-transcribe-3` | audio/transcriptions | audio_transcription | فشل (HTTP 402) | You need a subscription to access this API. |
| 47 | `voxtral-small-transcribe-3-0` | audio/transcriptions | audio_transcription | فشل (HTTP 402) | You need a subscription to access this API. |
| 48 | `voxtral-mini-tts-2603` | audio/speech | function_calling, fine_tuning, audio_speech | فشل (HTTP 402) | You need a subscription to access this API. |
| 49 | `voxtral-mini-tts-latest` | audio/speech | function_calling, fine_tuning, audio_speech | فشل (HTTP 402) | You need a subscription to access this API. |
| 50 | `voxtral-mini-tts-3-0` | audio/speech | audio_speech | فشل (HTTP 402) | You need a subscription to access this API. |
| 51 | `voxtral-mini-tts-3` | audio/speech | audio_speech | فشل (HTTP 402) | You need a subscription to access this API. |

## تفسير النتيجة

يُعد النموذج قابلًا للاستخدام في هذا الحساب إذا كان طلبه المحدود ناجحًا. أخطاء المصادقة أو الميزانية أو عدم توافق الواجهة تخص كل نموذج وتظهر في صفه؛ استمر الاختبار لبقية النماذج مهما كانت النتيجة.
