#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
全球股票实时报价（双源版）
- 优先：Finnhub（需要 FINNHUB_API_KEY）
- 兜底：腾讯行情接口（A股/港股/美股常用代码）

用法：
  py .\scripts\global_quotes_dual.py
  py .\scripts\global_quotes_dual.py --symbols AAPL,MSFT,00700.HK,600519.SS,000001.SZ
  py .\scripts\global_quotes_dual.py --json
"""

import argparse
import json
import os
import re
import sys
import time
from dataclasses import dataclass, asdict
from typing import List, Optional, Tuple

import requests

DEFAULT_SYMBOLS = ["AAPL", "MSFT", "NVDA", "TSLA", "00700.HK", "09988.HK", "600519.SS", "601318.SS"]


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
    source: str


def to_tencent_symbol(symbol: str) -> Optional[str]:
    s = symbol.strip().upper()
    if re.fullmatch(r"\d{6}\.SS", s):
        return "sh" + s[:6]
    if re.fullmatch(r"\d{6}\.SZ", s):
        return "sz" + s[:6]
    if re.fullmatch(r"\d{5}\.HK", s):
        return "hk" + s[:5]
    if re.fullmatch(r"[A-Z]{1,6}", s):
        return "us" + s
    return None


def fetch_finnhub(symbol: str, api_key: str, timeout: int = 10) -> Quote:
    url = "https://finnhub.io/api/v1/quote"
    r = requests.get(url, params={"symbol": symbol, "token": api_key}, timeout=timeout)
    r.raise_for_status()
    d = r.json()
    return Quote(
        symbol=symbol,
        current=float(d.get("c", 0) or 0),
        change=float(d.get("d", 0) or 0),
        pct_change=float(d.get("dp", 0) or 0),
        high=float(d.get("h", 0) or 0),
        low=float(d.get("l", 0) or 0),
        open=float(d.get("o", 0) or 0),
        prev_close=float(d.get("pc", 0) or 0),
        ts=int(d.get("t", 0) or int(time.time())),
        source="finnhub",
    )


def fetch_tencent(symbol: str, timeout: int = 10) -> Quote:
    q = to_tencent_symbol(symbol)
    if not q:
        raise ValueError(f"unsupported symbol for tencent fallback: {symbol}")

    url = f"https://qt.gtimg.cn/q={q}"
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    txt = r.content.decode("gbk", errors="ignore")

    # v_sh600519="51~贵州茅台~600519~1620.00~1615.00~1618.00~..."
    m = re.search(r'="(.*)";', txt)
    if not m:
        raise ValueError(f"unexpected response: {txt[:120]}")
    parts = m.group(1).split("~")
    if len(parts) < 35:
        raise ValueError(f"insufficient fields: {txt[:120]}")

    current = float(parts[3] or 0)
    prev_close = float(parts[4] or 0)
    open_ = float(parts[5] or 0)
    change = float(parts[31] or (current - prev_close))
    pct = float(parts[32] or ((change / prev_close * 100) if prev_close else 0))
    high = float(parts[33] or 0)
    low = float(parts[34] or 0)

    return Quote(
        symbol=symbol,
        current=current,
        change=change,
        pct_change=pct,
        high=high,
        low=low,
        open=open_,
        prev_close=prev_close,
        ts=int(time.time()),
        source="tencent",
    )


def fetch_quote(symbol: str, api_key: str) -> Tuple[Optional[Quote], Optional[str]]:
    if api_key:
        try:
            q = fetch_finnhub(symbol, api_key)
            if q.current > 0:
                return q, None
        except Exception as e:
            fin_err = str(e)
        else:
            fin_err = "finnhub_empty_quote"
    else:
        fin_err = "no_finnhub_key"

    try:
        q2 = fetch_tencent(symbol)
        return q2, None
    except Exception as e2:
        return None, f"finnhub={fin_err}; tencent={e2}"


def pretty(quotes: List[Quote]) -> str:
    headers = ["Symbol", "Price", "Chg", "Chg%", "Open", "High", "Low", "PrevClose", "Source", "Time"]
    rows = []
    for q in quotes:
        t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(q.ts))
        rows.append([
            q.symbol,
            f"{q.current:.4f}",
            f"{q.change:+.4f}",
            f"{q.pct_change:+.2f}%",
            f"{q.open:.4f}",
            f"{q.high:.4f}",
            f"{q.low:.4f}",
            f"{q.prev_close:.4f}",
            q.source,
            t,
        ])

    widths = [len(h) for h in headers]
    for r in rows:
        for i, c in enumerate(r):
            widths[i] = max(widths[i], len(c))

    def line(cols):
        return " | ".join(cols[i].ljust(widths[i]) for i in range(len(cols)))

    sep = "-+-".join("-" * w for w in widths)
    out = [line(headers), sep]
    out += [line(r) for r in rows]
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description="全球股票实时报价（双源）")
    p.add_argument("--symbols", default=",".join(DEFAULT_SYMBOLS), help="逗号分隔代码")
    p.add_argument("--json", action="store_true", help="JSON输出")
    args = p.parse_args()

    api_key = os.getenv("FINNHUB_API_KEY", "").strip()
    symbols = [x.strip() for x in args.symbols.split(",") if x.strip()]

    quotes: List[Quote] = []
    errors = []
    for s in symbols:
        q, err = fetch_quote(s, api_key)
        if q:
            quotes.append(q)
        else:
            errors.append({"symbol": s, "error": err})

    if args.json:
        print(json.dumps({"ok": len(errors) == 0, "quotes": [asdict(x) for x in quotes], "errors": errors}, ensure_ascii=False, indent=2))
        return

    if quotes:
        print(pretty(quotes))
    if errors:
        print("\n[WARN] 以下标的失败：")
        for e in errors:
            print(f"- {e['symbol']}: {e['error']}")
        sys.exit(1)


if __name__ == "__main__":
    main()
