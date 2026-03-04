#!/usr/bin/env python3
"""
Natural-language dispatcher for Cognos CSV export.

Use one sentence like:
  导出昨天湖州指标
  导出嘉兴3天前指标
  导出2026-03-01杭州指标
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys
from typing import List, Optional, Tuple


ZJ_CITIES = [
    "杭州",
    "宁波",
    "温州",
    "嘉兴",
    "湖州",
    "绍兴",
    "金华",
    "衢州",
    "舟山",
    "台州",
    "丽水",
]


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Dispatch Cognos export from one sentence.")
    parser.add_argument("--text", required=True, help="User message text.")
    parser.add_argument("--city", default="", help="Override city.")
    parser.add_argument("--date", default="", help="Override date (YYYY-M-D).")
    parser.add_argument(
        "--download-dir",
        default=str(pathlib.Path.home() / ".openclaw" / "workspace" / "media-out" / "cognos-csv"),
        help="Download directory for CSV exports.",
    )
    parser.add_argument(
        "--exporter",
        default=str(pathlib.Path(__file__).resolve().parent / "cognos_selenium_export.py"),
        help="Path to cognos_selenium_export.py",
    )
    parser.add_argument(
        "--urls-file",
        default=str(pathlib.Path.home() / "Desktop" / "address.txt"),
        help="Optional report URL list file path (defaults to ~/Desktop/address.txt).",
    )
    parser.add_argument("--username", default=os.getenv("COGNOS_USER", "rptuser"), help="Cognos username.")
    parser.add_argument("--password", default=os.getenv("COGNOS_PASS", ""), help="Cognos password.")
    parser.add_argument("--dry-run", action="store_true", help="Parse only, do not execute.")
    return parser.parse_args(argv)


def today() -> dt.date:
    return dt.date.today()


def normalize_date(d: dt.date) -> str:
    return f"{d.year}-{d.month}-{d.day}"


def extract_city(text: str) -> Optional[str]:
    m = re.search(r"地市[:：]?\s*([^\s，,。；;]+)", text)
    if m:
        return m.group(1).strip()
    for city in ZJ_CITIES:
        if city in text:
            return city
    return None


def extract_date(text: str) -> Optional[str]:
    txt = text.strip()

    if "昨天" in txt:
        return normalize_date(today() - dt.timedelta(days=1))
    if "前天" in txt:
        return normalize_date(today() - dt.timedelta(days=2))
    if "今天" in txt:
        return normalize_date(today())

    m = re.search(r"(\d+)\s*天前", txt)
    if m:
        days = int(m.group(1))
        if days >= 0:
            return normalize_date(today() - dt.timedelta(days=days))

    m = re.search(r"(20\d{2})[-/年\.](\d{1,2})[-/月\.](\d{1,2})日?", txt)
    if m:
        y, mo, da = map(int, m.groups())
        return normalize_date(dt.date(y, mo, da))

    m = re.search(r"(?<!\d)(\d{1,2})[-/月\.](\d{1,2})日?", txt)
    if m:
        mo, da = map(int, m.groups())
        y = today().year
        return normalize_date(dt.date(y, mo, da))

    return None


def list_csv_after(start_ts: float, folder: pathlib.Path) -> List[str]:
    if not folder.exists():
        return []
    files: List[pathlib.Path] = []
    for p in folder.glob("*.csv"):
        try:
            if p.stat().st_mtime >= start_ts - 1.0:
                files.append(p)
        except OSError:
            continue
    files.sort(key=lambda p: p.stat().st_mtime)
    return [str(p) for p in files]


def run_export(
    exporter: pathlib.Path,
    username: str,
    password: str,
    city: str,
    date_: str,
    download_dir: pathlib.Path,
    urls_file: pathlib.Path,
) -> Tuple[int, str, str]:
    cmd = [
        "py",
        str(exporter),
        "--username",
        username,
        "--password",
        password,
        "--city",
        city,
        "--date",
        date_,
        "--download-dir",
        str(download_dir),
        "--no-attach",
    ]
    if urls_file.exists():
        cmd.extend(["--urls-file", str(urls_file)])
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout, proc.stderr


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    msg = args.text or ""

    city = args.city or extract_city(msg) or "湖州"
    date_ = args.date or extract_date(msg) or normalize_date(today() - dt.timedelta(days=1))
    download_dir = pathlib.Path(args.download_dir).resolve()
    exporter = pathlib.Path(args.exporter).resolve()
    urls_file = pathlib.Path(args.urls_file).expanduser().resolve()

    payload = {
        "ok": False,
        "city": city,
        "date": date_,
        "download_dir": str(download_dir),
        "exporter": str(exporter),
        "urls_file": str(urls_file),
        "urls_file_exists": urls_file.exists(),
        "dry_run": bool(args.dry_run),
    }

    if not exporter.exists():
        payload["error"] = f"exporter_not_found: {exporter}"
        print(json.dumps(payload, ensure_ascii=True))
        return 2

    if args.dry_run:
        payload["ok"] = True
        print(json.dumps(payload, ensure_ascii=True))
        return 0

    if not args.password:
        payload["error"] = "missing_password"
        payload["hint"] = "Set COGNOS_PASS env var or pass --password."
        print(json.dumps(payload, ensure_ascii=True))
        return 3

    download_dir.mkdir(parents=True, exist_ok=True)
    started = dt.datetime.now().timestamp()
    rc, out, err = run_export(
        exporter=exporter,
        username=args.username,
        password=args.password,
        city=city,
        date_=date_,
        download_dir=download_dir,
        urls_file=urls_file,
    )
    files = list_csv_after(started, download_dir)

    payload.update(
        {
            "ok": rc == 0,
            "returncode": rc,
            "files": files,
            "stdout_tail": out.splitlines()[-30:],
            "stderr_tail": err.splitlines()[-30:],
        }
    )
    print(json.dumps(payload, ensure_ascii=True))
    return rc


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
