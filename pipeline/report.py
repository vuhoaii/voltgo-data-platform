import json
from datetime import date
from pathlib import Path


def dashboard(rows, path):
    html = Path(__file__).with_name("template.html").read_text(encoding="utf-8")
    data = json.dumps(
        rows,
        default=lambda x: x.isoformat() if isinstance(x, date) else float(x),
        ensure_ascii=False,
        allow_nan=False,
    ).replace("<", r"\u003c")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(html.replace("/*ROWS*/", data), encoding="utf-8")
    tmp.replace(path)
