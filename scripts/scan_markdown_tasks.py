import argparse
import re
import sys
import time
import unicodedata
from dataclasses import dataclass
from pathlib import Path


HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
CHECKBOX_RE = re.compile(r"^\s*(?:[-*+]\s*)?\[([ xX])\]\s*(.*)$")
STATUS_RE = re.compile(r"(?:الحالة|status)\s*[:：]\s*(.+)$", re.IGNORECASE)
COMPLETED_STATUSES = {
    "complete", "completed", "done", "finished", "closed", "resolved",
    "مكتمل", "مكتملة", "منجز", "منجزة", "انتهى", "انتهت", "تم",
}
PAUSED_STATUSES = {
    "paused", "on hold", "deferred", "suspended",
    "متوقف", "متوقفة", "مؤجل", "مؤجلة", "معلق", "معلقة", "موقوف", "موقوفة",
}
MONITOR_PHRASES = (
    "monitor setup", "monitoring setup", "setup monitoring",
    "تهيئة المراقبة", "اعداد المراقبة", "إعداد المراقبة", "إنشاء المراقبة",
    "مراقبة المهام", "مراقبة الأهداف", "متابعة المراقبة", "استكمال المهام المفتوحة",
)


@dataclass(frozen=True)
class Task:
    title: str
    status: str | None
    checked: bool | None


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).casefold()
    value = "".join(char for char in value if not unicodedata.combining(char) and char != "ـ")
    value = re.sub(r"^[^\w\u0600-\u06ff]+|[^\w\u0600-\u06ff]+$", "", value)
    return re.sub(r"\s+", " ", value)


def starts_with_status(value: str, statuses: set[str]) -> bool:
    normalized = normalize(value)
    return any(
        normalized == normalize(status) or normalized.startswith(f"{normalize(status)} ")
        for status in statuses
    )


def heading_task(line: str) -> Task | None:
    match = HEADING_RE.match(line)
    if not match or len(match.group(1)) < 2:
        return None
    title = match.group(2).strip()
    checked = None
    checkbox = CHECKBOX_RE.match(title)
    if checkbox:
        checked = checkbox.group(1).lower() == "x"
        title = checkbox.group(2).strip()
    status = None
    status_match = STATUS_RE.search(title)
    if status_match:
        status = status_match.group(1).strip()
        title = title[:status_match.start()].strip(" -–—:：")
    return Task(title=title, status=status, checked=checked)


def is_excluded(task: Task) -> bool:
    title = normalize(task.title)
    if any(normalize(phrase) in title for phrase in MONITOR_PHRASES):
        return True
    if starts_with_status(task.status or "", COMPLETED_STATUSES | PAUSED_STATUSES):
        return True
    if starts_with_status(task.title, COMPLETED_STATUSES | PAUSED_STATUSES):
        return True
    if task.checked is True:
        return True
    return False


def parse_tasks(markdown: str) -> list[str]:
    tasks: list[Task] = []
    for line in markdown.splitlines():
        task = heading_task(line)
        if task:
            tasks.append(task)
            continue
        if not tasks:
            continue
        status_line = re.sub(r"[*_`]", "", line.strip())
        status_line = re.sub(r"^[-*+]\s*", "", status_line)
        status_match = STATUS_RE.match(status_line)
        if status_match and tasks[-1].status is None:
            previous = tasks[-1]
            tasks[-1] = Task(previous.title, status_match.group(1).strip(), previous.checked)
    return [task.title for task in tasks if task.title and not is_excluded(task)]


def read_tasks(path: Path) -> list[str]:
    return parse_tasks(path.read_text(encoding="utf-8"))


def alert(tasks: list[str]) -> None:
    if tasks:
        print("مهام غير مكتملة:")
        for title in tasks:
            print(f"- {title}")
    else:
        print("لا توجد مهام غير مكتملة.")


def run(path: Path, polling: bool, interval: int) -> int:
    previous: set[str] = set()
    while True:
        try:
            tasks = read_tasks(path)
        except (OSError, UnicodeError) as exc:
            print(f"تعذرت قراءة ملف Markdown '{path}': {exc}", file=sys.stderr)
            return 2
        current = set(tasks)
        new_tasks = [task for task in tasks if task not in previous]
        if new_tasks:
            alert(new_tasks)
        elif not polling and not tasks:
            alert([])
        previous = current
        if not polling:
            return 0
        try:
            time.sleep(interval)
        except KeyboardInterrupt:
            return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan a supplied Markdown task snapshot and print local alerts.")
    parser.add_argument("markdown_file", type=Path, help="User-supplied Markdown snapshot")
    parser.add_argument("--poll", action="store_true", help="Re-read the file at the polling interval")
    parser.add_argument("--interval", type=int, default=300, help="Polling interval in seconds (default: 300)")
    args = parser.parse_args(argv)
    if args.interval < 1:
        parser.error("--interval must be at least 1 second")
    return run(args.markdown_file, args.poll, args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
