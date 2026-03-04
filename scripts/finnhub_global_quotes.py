#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Finnhub Pro 全球股票实时报价脚本
用法：
  1) 设置环境变量（PowerShell）
     $env:FINNHUB_API_KEY = "你的key"

  2) 查询默认标的
     py .\scripts\finnhub_global_quotes.py

  3) 查询指定标的
     py .\scripts\finnhub_global_quotes.py --symbols AAPL,MSFT,TSLA,00700.HK,600519.SS

  4) 输出 JSON
     py .\scripts\finnhub_global_quotes.py --json
"""

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass, asdict
from typing import List

import requests


DEFAULT_SYMBOLS = [
    "AAPL", "MSFT", "NVDA", "TSLA",  # 美股
    "00700.HK", "09988.HK",            # 港股
    "600519.SS", "601318.SS",          # A股
]


@dataclass
class Quote:
    symbol: str
    current: float
    change: float
    pct_change: float
    high: float
    low: float
    open: float
    prev_close: float
    ts: int


def fetch_quote(symbol: str, api_key: str, timeout: int = 10) -> Quote:
    url = "https://finnhub.io/api/v1/quote"
    params = {"symbol": symbol, "token": api_key}
    r = requests.get(url, params=params, timeout=timeout)
    r.raise_for_status()
    data = r.json()

    # Finnhub quote fields:
    # c current, d change, dp percent change, h high, l low, o open, pc prev close, t timestamp
    return Quote(
        symbol=symbol,
        current=float(data.get("c", 0) or 0),
        change=float(data.get("d", 0) or 0),
        pct_change=float(data.get("dp", 0) or 0),
        high=float(data.get("h", 0) or 0),
        low=float(data.get("l", 0) or 0),
        open=float(data.get("o", 0) or 0),
        prev_close=float(data.get("pc", 0) or 0),
        ts=int(data.get("t", 0) or 0),
    )


def pretty_table(quotes: List[Quote]) -> str:
    headers = ["Symbol", "Price", "Chg", "Chg%", "Open", "High", "Low", "PrevClose", "Time"]
    rows = []
    for q in quotes:
        t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(q.ts)) if q.ts else "-"
        rows.append([
            q.symbol,
            f"{q.current:.4f}",
            f"{q.change:+.4f}",
            f"{q.pct_change:+.2f}%",
            f"{q.open:.4f}",
            f"{q.high:.4f}",
            f"{q.low:.4f}",
            f"{q.prev_close:.4f}",
            t,
        ])

    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def fmt_row(cols):
        return " | ".join(c.ljust(widths[i]) for i, c in enumerate(cols))

    sep = "-+-".join("-" * w for w in widths)
    out = [fmt_row(headers), sep]
    out.extend(fmt_row(r) for r in rows)
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Finnhub Pro 全球股票实时报价")
    parser.add_argument("--symbols", type=str, default=",".join(DEFAULT_SYMBOLS), help="逗号分隔代码")
    parser.add_argument("--json", action="store_true", help="输出JSON")
    args = parser.parse_args()

    api_key = os.getenv("FINNHUB_API_KEY", "").strip()
    if not api_key:
        print("[ERROR] 未检测到 FINNHUB_API_KEY 环境变量。", file=sys.stderr)
        print("PowerShell 设置示例：$env:FINNHUB_API_KEY = \"你的key\"", file=sys.stderr)
        sys.exit(2)

    symbols = [s.strip() for s in args.symbols.split(",") if s.strip()]
    quotes = []
    errors = []

    for s in symbols:
        try:
            q = fetch_quote(s, api_key)
            quotes.append(q)
        except Exception as e:
            errors.append((s, str(e)))

    if args.json:
        payload = {
            "ok": len(errors) == 0,
            "quotes": [asdict(q) for q in quotes],
            "errors": [{"symbol": s, "error": e} for s, e in errors],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        if quotes:
            print(pretty_table(quotes))
        if errors:
            print("\n[WARN] 以下标的查询失败：")
            for s, e in errors:
                print(f"- {s}: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
