# ماسح مهام Markdown المحلي

يقرأ السكربت لقطة Markdown يحددها المستخدم، ويطبع عناوين المهام غير المكتملة في الطرفية. لا يقرأ ChatGPT Library مباشرة ولا يرسل رسائل إلى أي خدمة.

```bash
python scripts/scan_markdown_tasks.py /path/to/snapshot.md
python scripts/scan_markdown_tasks.py /path/to/snapshot.md --poll --interval 300
python -m pytest tests/test_scan_markdown_tasks.py -v
```

يتعرف الماسح على عناوين Markdown، وحالة `الحالة:` أو `Status:` في العنوان أو أسفل العنوان، ومربعات الاختيار في العناوين. يستبعد الحالات المكتملة أو المؤجلة/المتوقفة، والعناوين التي تصف إعداد المراقبة. في وضع الاستطلاع، يمنع تكرار التنبيه للمهمة ما دامت ظاهرة في قراءتين متتاليتين. التنبيه محلي على `stdout`، أي مخرجات الطرفية.
