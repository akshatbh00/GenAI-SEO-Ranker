"""
src/report_writer.py  —  REPORT WRITER
"""

import os
from datetime import datetime

REPORTS_DIR = "./reports"


def save_report(url: str, report_text: str) -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_url = (
        url.replace("https://", "")
           .replace("http://",  "")
           .replace("/", "_")
           .replace(".", "_")
           [:40]
    )
    filename = f"audit_{safe_url}_{timestamp}.txt"
    filepath = os.path.join(REPORTS_DIR, filename)

    header = (
        f"WEBSITE SEO AUDIT REPORT\n"
        f"URL:       {url}\n"
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"{'=' * 60}\n\n"
    )

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(header + report_text)

    return filepath