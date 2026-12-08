import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts.scan_markdown_tasks import parse_tasks, read_tasks, run


class ParseTasksTests(unittest.TestCase):
    def test_includes_unfinished_arabic_and_english_statuses(self):
        markdown = """## مهمة عربية — الحالة: قيد التنفيذ
## English task — Status: In Progress
## Task with Arabic body status
الحالة: جارٍ العمل عليها
"""
        self.assertEqual(
            parse_tasks(markdown),
            ["مهمة عربية", "English task", "Task with Arabic body status"],
        )

    def test_excludes_completed_paused_and_monitor_setup_entries(self):
        markdown = """## Finished task — status: complete
## Completed Arabic
الحالة: مكتملة
## Paused task — Status: paused
## مؤجلة
الحالة: مؤجل
## Monitor setup
## إعداد المراقبة
## Open task
الحالة: نشطة
"""
        self.assertEqual(parse_tasks(markdown), ["Open task"])

    def test_parses_tracker_document_and_bold_arabic_status_bullets(self):
        markdown = """# الأهداف
## تنظيم كيب
- **الحالة:** غير مكتمل.
## استكمال المهام المفتوحة
- **الحالة:** إعداد الجدولة مكتمل؛ المتابعة مفعّلة كل 30 دقيقة.
## مهمة بانتظار القرار
- **الحالة:** متوقفة بانتظار قرار المستخدم؛ لا تُستأنف تلقائيًا.
"""
        self.assertEqual(parse_tasks(markdown), ["تنظيم كيب"])

    def test_excludes_checked_heading_and_keeps_unchecked_heading(self):
        markdown = """## [x] Already done
## [ ] Still open
"""
        self.assertEqual(parse_tasks(markdown), ["Still open"])

    def test_reads_a_user_supplied_markdown_file(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.md"
            path.write_text("## مثال من المشروع\nالحالة: مفتوحة\n", encoding="utf-8")
            self.assertEqual(read_tasks(path), ["مثال من المشروع"])

    def test_polling_does_not_repeat_an_alert_for_a_continuing_task(self):
        output = StringIO()
        with patch("scripts.scan_markdown_tasks.read_tasks", return_value=["مهمة مستمرة"]), patch(
            "scripts.scan_markdown_tasks.time.sleep", side_effect=[None, KeyboardInterrupt]
        ), redirect_stdout(output):
            self.assertEqual(run(Path("snapshot.md"), polling=True, interval=300), 0)
        self.assertEqual(output.getvalue().count("مهمة مستمرة"), 1)

    def test_unreadable_file_fails_plainly(self):
        error = StringIO()
        with redirect_stderr(error):
            result = run(Path("missing-task-snapshot.md"), polling=False, interval=300)
        self.assertEqual(result, 2)
        self.assertIn("تعذرت قراءة ملف Markdown", error.getvalue())


if __name__ == "__main__":
    unittest.main()
