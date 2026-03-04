#!/usr/bin/env python3
"""
Cognos report CSV exporter with Selenium + Edge.

Workflow for each URL:
1) Open report URL
2) Login if login form is shown
3) Set date + city prompt values
4) Run report (best effort)
5) Choose CSV format view and save exported CSV

Defaults target your 4 report URLs. City/date are configurable.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import pathlib
import re
import shutil
import sys
import time
import urllib.parse
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from selenium import webdriver
from selenium.common.exceptions import (
    InvalidElementStateException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select


DEFAULT_URLS = [
    "http://10.212.249.186:9300/p2pd/servlet/dispatch?b_action=cognosViewer&ui.action=run&ui.object=%2fcontent%2ffolder%5b%40name%3d%27Reports%27%5d%2ffolder%5b%40name%3d%27%e7%94%a8%e6%88%b7%e8%87%aa%e5%ae%9a%e4%b9%89%e6%8a%a5%e8%a1%a8%27%5d%2ffolder%5b%40name%3d%274G-ENODEB%27%5d%2ffolder%5b%40name%3d%27%e6%b5%99%e6%b1%9f%27%5d%2freport%5b%40name%3d%275GSA%e9%a1%b5%e9%9d%a2%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a5%27%5d&ui.name=5GSA%e9%a1%b5%e9%9d%a2%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a5&run.outputFormat=&run.prompt=true&ui.backURL=%2fp2pd%2fservlet%2fdispatch%3fb_action%3dxts.run%26m%3dportal%2fcc.xts%26m_folder%3diC5C804FD37554FCB87BCAF1D30D61E90%26m_pagerfrom%3d1%26m_pg_e%3d1%26m_pagerto%3d99&now=Thu%20Aug%2001%202024%2009:31:02%20GMT+0800",
    "http://10.212.249.186:9300/p2pd/servlet/dispatch?b_action=cognosViewer&ui.action=run&ui.object=%2fcontent%2ffolder%5b%40name%3d%27Reports%27%5d%2ffolder%5b%40name%3d%27%e7%94%a8%e6%88%b7%e8%87%aa%e5%ae%9a%e4%b9%89%e6%8a%a5%e8%a1%a8%27%5d%2ffolder%5b%40name%3d%274G-ENODEB%27%5d%2ffolder%5b%40name%3d%27%e6%b5%99%e6%b1%9f%27%5d%2freport%5b%40name%3d%275GSA%e8%a7%86%e9%a2%91%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a520240530%27%5d&ui.name=5GSA%e8%a7%86%e9%a2%91%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a520240530&run.outputFormat=&run.prompt=true&ui.backURL=%2fp2pd%2fservlet%2fdispatch%3fb_action%3dxts.run%26m%3dportal%2fcc.xts%26m_folder%3diC5C804FD37554FCB87BCAF1D30D61E90%26m_pagerfrom%3d1%26m_pg_e%3d1%26m_pagerto%3d77&now=Thu%20Aug%2001%202024%2009:11:38%20GMT+0800",
    "http://10.212.249.186:9300/p2pd/servlet/dispatch?b_action=cognosViewer&ui.action=run&ui.object=%2fcontent%2ffolder%5b%40name%3d%27Reports%27%5d%2ffolder%5b%40name%3d%27%e7%94%a8%e6%88%b7%e8%87%aa%e5%ae%9a%e4%b9%89%e6%8a%a5%e8%a1%a8%27%5d%2ffolder%5b%40name%3d%274G-ENODEB%27%5d%2ffolder%5b%40name%3d%27%e6%b5%99%e6%b1%9f%27%5d%2freport%5b%40name%3d%275GSA%e9%a1%b5%e9%9d%a2%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a5%27%5d&ui.name=5GSA%e9%a1%b5%e9%9d%a2%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a5&run.outputFormat=&run.prompt=true&ui.backURL=%2fp2pd%2fservlet%2fdispatch%3fb_action%3dxts.run%26m%3dportal%2fcc.xts%26m_folder%3diC5C804FD37554FCB87BCAF1D30D61E90%26m_pagerfrom%3d1%26m_pg_e%3d1%26m_pagerto%3d99&now=Thu%20Aug%2001%202024%2009:31:02%20GMT+0800",
    "http://10.212.249.186:9300/p2pd/servlet/dispatch?b_action=cognosViewer&ui.action=run&ui.object=%2fcontent%2ffolder%5b%40name%3d%27Reports%27%5d%2ffolder%5b%40name%3d%27%e7%94%a8%e6%88%b7%e8%87%aa%e5%ae%9a%e4%b9%89%e6%8a%a5%e8%a1%a8%27%5d%2ffolder%5b%40name%3d%274G-ENODEB%27%5d%2ffolder%5b%40name%3d%27%e6%b5%99%e6%b1%9f%27%5d%2freport%5b%40name%3d%275GSA%e8%a7%86%e9%a2%91%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a520240530%27%5d&ui.name=5GSA%e8%a7%86%e9%a2%91%e5%b0%8f%e5%8c%ba%e6%97%a5%e6%8a%a520240530&run.outputFormat=&run.prompt=true&ui.backURL=%2fp2pd%2fservlet%2fdispatch%3fb_action%3dxts.run%26m%3dportal%2fcc.xts%26m_folder%3diC5C804FD37554FCB87BCAF1D30D61E90%26m_pagerfrom%3d1%26m_pg_e%3d1%26m_pagerto%3d77&now=Thu%20Aug%2001%202024%2009:11:38%20GMT+0800",
]


DATE_INPUT_SELECTORS = [
    (By.CSS_SELECTOR, "input[id^='txtDate']"),
    (By.CSS_SELECTOR, "input[id*='DateN']"),
    (By.CSS_SELECTOR, "input[name='p_v_date']"),
    (By.XPATH, "//*[contains(normalize-space(.), '\u65e5\u671f')]/following::input[1]"),
    (By.XPATH, "//input[contains(@name,'date') or contains(@id,'date')]"),
]

CITY_SELECT_SELECTORS = [
    (By.CSS_SELECTOR, "select[id^='PRMT_SV_']"),
    (By.CSS_SELECTOR, "select[name='p_v_city']"),
    (By.XPATH, "//*[contains(normalize-space(.), '\u5730\u5e02')]/following::select[1]"),
    (By.XPATH, "//select[contains(@name,'city') or contains(@id,'city')]"),
]

CITY_INPUT_SELECTORS = [
    (By.XPATH, "//*[contains(normalize-space(.), '\u5730\u5e02')]/following::input[1]"),
    (By.XPATH, "//input[contains(@name,'city') or contains(@id,'city')]"),
]

RUN_BUTTON_SELECTORS = [
    (By.XPATH, "//a[contains(@title,'\u8fd0\u884c')]"),
    (By.XPATH, "//a[contains(@title,'Run')]"),
    (By.XPATH, "//img[contains(@alt,'\u8fd0\u884c')]/ancestor::*[self::a or self::button][1]"),
    (By.XPATH, "//img[contains(@alt,'Run')]/ancestor::*[self::a or self::button][1]"),
]

FORMAT_MENU_SELECTORS = [
    (By.CSS_SELECTOR, "table[id$='_runIn']"),
    (By.CSS_SELECTOR, "table[id*='runIn']"),
    (By.XPATH, "//a[contains(@title,'\u67e5\u770b')]"),
    (By.XPATH, "//a[contains(normalize-space(.), '\u683c\u5f0f\u67e5\u770b')]"),
    (By.XPATH, "//*[@id='_NS_runIn' or contains(@id,'_runIn')]"),
    (By.XPATH, "//img[contains(@alt,'\u67e5\u770b')]/ancestor::*[self::a or self::button][1]"),
]

CSV_LINK_SELECTORS = [
    (By.XPATH, "//a[contains(normalize-space(.), 'CSV')]"),
    (By.XPATH, "//*[contains(normalize-space(.), 'CSV') and (self::div or self::td or self::li)]"),
    (By.XPATH, "//*[contains(normalize-space(.), 'CSV') and (self::a or self::button or self::span)]"),
]

EXCEL_OPTION_SELECTORS = [
    (By.XPATH, "//*[contains(normalize-space(.), '\u4ee5 Excel \u9009\u9879\u67e5\u770b')]"),
    (By.XPATH, "//*[contains(normalize-space(.), 'Excel \u9009\u9879\u67e5\u770b')]"),
    (By.XPATH, "//*[contains(normalize-space(.), 'Excel') and contains(normalize-space(.), '\u9009\u9879')]"),
]

LOGIN_USER_SELECTORS = [
    (By.NAME, "CAMUsername"),
    (By.NAME, "username"),
    (By.NAME, "j_username"),
    (By.ID, "CAMUsername"),
    (By.ID, "username"),
    (By.CSS_SELECTOR, "input[type='text']"),
]

LOGIN_PASS_SELECTORS = [
    (By.NAME, "CAMPassword"),
    (By.NAME, "password"),
    (By.NAME, "j_password"),
    (By.ID, "CAMPassword"),
    (By.ID, "password"),
    (By.CSS_SELECTOR, "input[type='password']"),
]

LOGIN_BUTTON_SELECTORS = [
    (By.XPATH, "//input[@type='submit']"),
    (By.XPATH, "//button[@type='submit']"),
    (By.XPATH, "//input[contains(@value,'\u767b\u5f55') or contains(@value,'Log')]"),
    (By.XPATH, "//button[contains(normalize-space(.), '\u767b\u5f55') or contains(normalize-space(.), 'Log')]"),
]

EXPORT_DIALOG_KEYWORDS = [
    "\u62a5\u8868\u6b63\u5728\u8fd0\u884c",
    "\u9009\u62e9\u4e00\u79cd\u53d1\u9001\u65b9\u5f0f",
    "\u53d1\u9001\u65b9\u5f0f",
    "report is running",
    "choose a delivery",
    "delivery method",
]

EXPORT_DIALOG_ACTIONS = [
    "\u5728\u7ebf\u67e5\u770b",
    "\u7acb\u5373\u67e5\u770b",
    "\u67e5\u770b",
    "\u7b49\u5f85",
    "\u786e\u5b9a",
    "View",
    "Wait",
    "OK",
]


def log(msg: str) -> None:
    ts = dt.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def yesterday_date_str() -> str:
    y = dt.date.today() - dt.timedelta(days=1)
    return f"{y.year}-{y.month}-{y.day}"


def slugify(text: str) -> str:
    cleaned = re.sub(r"\s+", "_", text.strip())
    cleaned = re.sub(r"[^0-9A-Za-z_\u4e00-\u9fff-]+", "", cleaned)
    return cleaned[:80] or "report"


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export Cognos reports to CSV via Selenium.")
    parser.add_argument("--username", default=os.getenv("COGNOS_USER", "rptuser"), help="Cognos username.")
    parser.add_argument(
        "--password",
        default=os.getenv("COGNOS_PASS", ""),
        help="Cognos password (recommended: pass via env/secret).",
    )
    parser.add_argument("--city", default="\u6e56\u5dde", help="Default city prompt value.")
    parser.add_argument("--city-all", default="\u5168\u90e8\u663e\u793a", help="City value used for city-level reports.")
    parser.add_argument(
        "--city-all-keywords",
        default="5GSA\u9875\u9762\u5730\u5e02\u6708\u62a5;5GSA\u89c6\u9891\u5730\u5e02\u6708\u62a5;4G_DPI\u6570\u636e\u8d28\u5dee\u5730\u5e02\u6708\u62a5;4G_DPI\u6570\u636e\u8d28\u5dee\u5730\u5e02\u65e5\u62a5;\u5730\u5e02\u6708\u62a5;\u5730\u5e02\u65e5\u62a5",
        help="Semicolon-separated report-name keywords to use --city-all instead of --city.",
    )
    parser.add_argument("--date", default=yesterday_date_str(), help="Date prompt value. Default: yesterday.")
    parser.add_argument(
        "--download-dir",
        default=str(pathlib.Path.cwd() / "_tmp_out" / "cognos_csv"),
        help="Folder where CSV files are saved.",
    )
    parser.add_argument(
        "--attach-debugger",
        default="127.0.0.1:9222",
        help="Attach to existing browser CDP address. Use --no-attach to disable.",
    )
    parser.add_argument("--no-attach", action="store_true", help="Launch new Edge session instead of attaching.")
    parser.add_argument("--headless", action="store_true", help="Headless mode (only for --no-attach).")
    parser.add_argument("--timeout", type=int, default=25, help="Element wait timeout seconds.")
    parser.add_argument("--download-timeout", type=int, default=180, help="Download wait timeout seconds.")
    parser.add_argument("--export-retries", type=int, default=3, help="Retry count when export result looks incomplete.")
    parser.add_argument(
        "--small-row-threshold",
        type=int,
        default=50,
        help="If a '\\u5c0f\\u533a' report has <= this many rows, treat as suspicious and retry.",
    )
    parser.add_argument(
        "--allow-table-fallback",
        action="store_true",
        help="Allow HTML table fallback when true CSV export is unavailable.",
    )
    parser.add_argument("--keep-side-files", action="store_true", help="Keep non-CSV side artifacts (xls/xlsx/etc).")
    parser.add_argument("--edge-binary", default="", help="Custom Edge binary path.")
    parser.add_argument(
        "--urls-file",
        default=os.getenv("COGNOS_URLS_FILE", ""),
        help="Optional text file path that contains report URLs. If provided and parsed, overrides --urls.",
    )
    parser.add_argument(
        "--urls",
        nargs="+",
        default=DEFAULT_URLS,
        help="Report URLs. Defaults to 4 built-in URLs.",
    )
    return parser.parse_args(argv)


def normalize_url_from_bytes(raw: bytes) -> Optional[str]:
    s = raw.strip()
    if not s:
        return None
    if not (s.startswith(b"http://") or s.startswith(b"https://")):
        s = b"http://" + s

    # Encode non-ASCII bytes and spaces so mixed-encoding source files are still usable.
    out: List[str] = []
    for b in s:
        if b == 0x20:
            out.append("%20")
        elif 0x21 <= b <= 0x7E:
            out.append(chr(b))
        else:
            out.append(f"%{b:02X}")
    url = "".join(out)
    return url if "/p2pd/servlet/dispatch?" in url else None


def load_urls_from_file(path: pathlib.Path) -> List[str]:
    data = path.read_bytes()
    urls: List[str] = []
    seen = set()
    for line in data.splitlines():
        raw = line.strip()
        if not raw or b"/p2pd/servlet/dispatch?" not in raw:
            continue

        start = -1
        for marker in (b"http://", b"https://", b"10.", b"172.", b"192.168.", b"127."):
            pos = raw.find(marker)
            if pos >= 0:
                start = pos
                break
        if start < 0:
            continue

        url = normalize_url_from_bytes(raw[start:])
        if url and url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def build_driver(args: argparse.Namespace, download_dir: pathlib.Path) -> webdriver.Edge:
    options = webdriver.EdgeOptions()
    options.use_chromium = True
    if args.edge_binary:
        options.binary_location = args.edge_binary

    if args.no_attach:
        prefs = {
            "download.default_directory": str(download_dir),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
        }
        options.add_experimental_option("prefs", prefs)
        if args.headless:
            options.add_argument("--headless=new")
    else:
        options.add_experimental_option("debuggerAddress", args.attach_debugger)

    driver = webdriver.Edge(options=options)
    driver.set_page_load_timeout(120)
    driver.implicitly_wait(0)
    return driver


def switch_to_frame_path(driver: webdriver.Edge, path: Sequence[int]) -> bool:
    try:
        driver.switch_to.default_content()
        for idx in path:
            frames = driver.find_elements(By.CSS_SELECTOR, "frame,iframe")
            if idx >= len(frames):
                return False
            driver.switch_to.frame(frames[idx])
        return True
    except WebDriverException:
        return False


def iter_frame_paths(driver: webdriver.Edge, max_depth: int = 4) -> Iterable[Tuple[int, ...]]:
    queue: List[Tuple[int, ...]] = [tuple()]
    while queue:
        path = queue.pop(0)
        yield path
        if len(path) >= max_depth:
            continue
        if not switch_to_frame_path(driver, path):
            continue
        try:
            frames = driver.find_elements(By.CSS_SELECTOR, "frame,iframe")
        except WebDriverException:
            continue
        for idx in range(len(frames)):
            queue.append(path + (idx,))


def find_first_anywhere(
    driver: webdriver.Edge,
    selectors: Sequence[Tuple[str, str]],
    timeout_sec: int,
    visible: bool = True,
    max_depth: int = 4,
) -> Tuple[Optional[Tuple[int, ...]], Optional[object]]:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        for path in iter_frame_paths(driver, max_depth=max_depth):
            if not switch_to_frame_path(driver, path):
                continue
            for by, expr in selectors:
                try:
                    elements = driver.find_elements(by, expr)
                except WebDriverException:
                    continue
                for elem in elements:
                    try:
                        if visible and not elem.is_displayed():
                            continue
                        return path, elem
                    except StaleElementReferenceException:
                        continue
                    except WebDriverException:
                        continue
        time.sleep(0.25)
    return None, None


def click_element(driver: webdriver.Edge, path: Sequence[int], elem: object) -> bool:
    if not switch_to_frame_path(driver, path):
        return False
    try:
        elem.click()
        return True
    except (WebDriverException, StaleElementReferenceException):
        try:
            driver.execute_script("arguments[0].click();", elem)
            return True
        except WebDriverException:
            return False


def click_first_anywhere(
    driver: webdriver.Edge,
    selectors: Sequence[Tuple[str, str]],
    timeout_sec: int,
    visible: bool = True,
) -> bool:
    path, elem = find_first_anywhere(driver, selectors, timeout_sec=timeout_sec, visible=visible)
    if elem is None or path is None:
        return False
    return click_element(driver, path, elem)


def set_input_value(driver: webdriver.Edge, selectors: Sequence[Tuple[str, str]], value: str, timeout_sec: int) -> bool:
    path, elem = find_first_anywhere(driver, selectors, timeout_sec=timeout_sec, visible=True)
    if elem is None or path is None:
        return False
    if not switch_to_frame_path(driver, path):
        return False
    try:
        elem.click()
        elem.send_keys(Keys.CONTROL, "a")
        elem.send_keys(Keys.DELETE)
        elem.send_keys(value)
        elem.send_keys(Keys.TAB)
        driver.execute_script(
            "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
            "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
            elem,
        )
        return True
    except (InvalidElementStateException, WebDriverException):
        try:
            driver.execute_script(
                "arguments[0].value=arguments[1];"
                "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
                "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
                elem,
                value,
            )
            return True
        except WebDriverException:
            return False


def _norm(s: str) -> str:
    return "".join((s or "").strip().split()).lower()


def _select_option_by_value_like(sel: Select, target: str) -> bool:
    norm_target = _norm(target)
    if not norm_target:
        return False
    try:
        sel.select_by_visible_text(target)
        return True
    except NoSuchElementException:
        pass

    for option in sel.options:
        txt = (option.text or "").strip()
        val = (option.get_attribute("value") or "").strip()
        dv = (option.get_attribute("dv") or "").strip()
        candidates = (txt, val, dv)
        norms = [_norm(x) for x in candidates if x]
        if any(norm_target == n for n in norms):
            option.click()
            return True

    for option in sel.options:
        txt = (option.text or "").strip()
        val = (option.get_attribute("value") or "").strip()
        dv = (option.get_attribute("dv") or "").strip()
        combined = " ".join((txt, val, dv))
        if norm_target in _norm(combined):
            option.click()
            return True
    return False


def _to_month_key(date_text: str) -> Optional[str]:
    t = (date_text or "").strip()
    m = re.search(r"(\d{4})[-/婵?](\d{1,2})", t)
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2))
    if not (1 <= mo <= 12):
        return None
    return f"{y:04d}-{mo:02d}"


def set_date_or_month(driver: webdriver.Edge, date_text: str, timeout_sec: int) -> bool:
    # Daily reports: date text input.
    if set_input_value(driver, DATE_INPUT_SELECTORS, date_text, timeout_sec=timeout_sec):
        return True

    month_key = _to_month_key(date_text)
    if not month_key:
        return False

    # Some reports are monthly and provide a month dropdown (YYYY-MM).
    deadline = time.time() + timeout_sec
    best_fallback: Optional[Tuple[Tuple[int, ...], str]] = None
    while time.time() < deadline:
        for path in iter_frame_paths(driver, max_depth=4):
            if not switch_to_frame_path(driver, path):
                continue
            try:
                selects = driver.find_elements(By.CSS_SELECTOR, "select")
            except WebDriverException:
                continue
            for elem in selects:
                try:
                    if not elem.is_displayed():
                        continue
                    sel = Select(elem)
                    month_options: List[str] = []
                    for opt in sel.options:
                        t = (opt.text or "").strip()
                        v = (opt.get_attribute("value") or "").strip()
                        d = (opt.get_attribute("dv") or "").strip()
                        for c in (t, v, d):
                            if re.fullmatch(r"\d{4}-\d{2}", c):
                                month_options.append(c)
                                break
                    if len(month_options) < 3:
                        continue

                    if _select_option_by_value_like(sel, month_key):
                        return True

                    # Target month not in list: choose nearest previous month if possible.
                    months = sorted(set(month_options))
                    le = [m for m in months if m <= month_key]
                    pick = le[-1] if le else months[0]
                    best_fallback = (path, pick)
                except (WebDriverException, StaleElementReferenceException):
                    continue
        if best_fallback:
            pth, pick = best_fallback
            if switch_to_frame_path(driver, pth):
                try:
                    for elem in driver.find_elements(By.CSS_SELECTOR, "select"):
                        if not elem.is_displayed():
                            continue
                        sel = Select(elem)
                        if _select_option_by_value_like(sel, pick):
                            log(f"Month {month_key} not found, fallback to {pick}.")
                            return True
                except WebDriverException:
                    pass
        time.sleep(0.25)
    return False


def set_city(driver: webdriver.Edge, city: str, timeout_sec: int) -> bool:
    norm_city = _norm(city)

    # First find a select that actually contains city options.
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        for path in iter_frame_paths(driver, max_depth=4):
            if not switch_to_frame_path(driver, path):
                continue
            try:
                selects = driver.find_elements(By.CSS_SELECTOR, "select")
            except WebDriverException:
                continue
            for elem in selects:
                try:
                    if not elem.is_displayed():
                        continue
                    sel = Select(elem)
                    option_text = " ".join(
                        ((o.text or "") + " " + (o.get_attribute("value") or "") + " " + (o.get_attribute("dv") or ""))
                        for o in sel.options
                    )
                    if norm_city not in _norm(option_text):
                        continue
                    if _select_option_by_value_like(sel, city):
                        return True
                except (WebDriverException, StaleElementReferenceException):
                    continue
        time.sleep(0.25)

    # Fallback: previous generic selectors.
    path, elem = find_first_anywhere(driver, CITY_SELECT_SELECTORS, timeout_sec=2, visible=True)
    if elem is not None and path is not None and switch_to_frame_path(driver, path):
        try:
            if (elem.tag_name or "").lower() == "select":
                sel = Select(elem)
                if _select_option_by_value_like(sel, city):
                    return True
        except WebDriverException:
            pass

    return set_input_value(driver, CITY_INPUT_SELECTORS, city, timeout_sec=timeout_sec)


def is_login_required(driver: webdriver.Edge) -> bool:
    _path, password_box = find_first_anywhere(driver, LOGIN_PASS_SELECTORS, timeout_sec=3, visible=True)
    return password_box is not None


def login_if_needed(driver: webdriver.Edge, username: str, password: str, timeout_sec: int) -> None:
    if not is_login_required(driver):
        return
    if not password:
        raise RuntimeError("Login page detected but password is empty. Use --password.")

    log("Login page detected, submitting credentials.")
    set_input_value(driver, LOGIN_USER_SELECTORS, username, timeout_sec=timeout_sec)
    ok_pass = set_input_value(driver, LOGIN_PASS_SELECTORS, password, timeout_sec=timeout_sec)
    if not ok_pass:
        raise RuntimeError("Unable to fill password field on login page.")

    clicked = click_first_anywhere(driver, LOGIN_BUTTON_SELECTORS, timeout_sec=5, visible=True)
    if not clicked:
        # Fallback: press Enter in password input.
        path, elem = find_first_anywhere(driver, LOGIN_PASS_SELECTORS, timeout_sec=3, visible=True)
        if path is not None and elem is not None and switch_to_frame_path(driver, path):
            elem.send_keys(Keys.ENTER)

    # Wait login to finish.
    end = time.time() + timeout_sec
    while time.time() < end:
        if not is_login_required(driver):
            return
        time.sleep(0.4)
    log("Login form still visible after timeout; continuing with best effort.")


def get_report_name(driver: webdriver.Edge, url: str, fallback_idx: int) -> str:
    title_selectors = [
        (By.XPATH, "//h1"),
        (By.XPATH, "//*[self::span or self::div][contains(@class,'title')]"),
    ]
    path, elem = find_first_anywhere(driver, title_selectors, timeout_sec=3, visible=True)
    if path is not None and elem is not None:
        try:
            txt = (elem.text or "").strip()
            if txt:
                return txt
        except WebDriverException:
            pass

    parsed = urllib.parse.urlparse(url)
    q = urllib.parse.parse_qs(parsed.query)
    ui_name = q.get("ui.name", [])
    if ui_name and ui_name[0]:
        return urllib.parse.unquote(ui_name[0])

    return f"report_{fallback_idx}"


def try_click_by_text_js(driver: webdriver.Edge, text_fragment: str) -> bool:
    script = """
const needle = arguments[0];
const nodes = Array.from(document.querySelectorAll("a,button,span,div,li,td"));
for (const n of nodes) {
  const t = (n.innerText || n.textContent || "").trim();
  if (t.includes(needle)) {
    n.click();
    return true;
  }
}
return false;
"""
    for path in iter_frame_paths(driver, max_depth=4):
        if not switch_to_frame_path(driver, path):
            continue
        try:
            ok = driver.execute_script(script, text_fragment)
            if ok:
                return True
        except WebDriverException:
            continue
    return False


def click_csv_export_entry(driver: webdriver.Edge) -> bool:
    # Step 1: try direct CSV entry (some reports show it immediately)
    if click_first_anywhere(driver, CSV_LINK_SELECTORS, timeout_sec=2, visible=True):
        return True

    # Step 2: open "閺嶇厧绱￠弻銉ф箙 / 閺囧瓨鏁奸幎銉ㄣ€冮弽鐓庣础" menu
    if not click_first_anywhere(driver, FORMAT_MENU_SELECTORS, timeout_sec=4, visible=True):
        # Fallback by text.
        try_click_by_text_js(driver, "\u683c\u5f0f\u67e5\u770b")
        try_click_by_text_js(driver, "\u66f4\u6539\u62a5\u8868\u683c\u5f0f")

    time.sleep(0.5)
    if click_first_anywhere(driver, CSV_LINK_SELECTORS, timeout_sec=2, visible=True):
        return True

    # Step 3: click "Excel 闁銆嶉弻銉ф箙" then choose CSV.
    if click_first_anywhere(driver, EXCEL_OPTION_SELECTORS, timeout_sec=3, visible=True):
        time.sleep(0.5)
        if click_first_anywhere(driver, CSV_LINK_SELECTORS, timeout_sec=4, visible=True):
            return True

    # Step 4: JS text fallback.
    for text in ("\u4ee5 CSV \u683c\u5f0f\u67e5\u770b", "CSV \u683c\u5f0f\u67e5\u770b", "CSV"):
        if try_click_by_text_js(driver, text):
            return True

    return False


def preferred_viewer_frame_paths(driver: webdriver.Edge, max_depth: int = 4) -> List[Tuple[int, ...]]:
    """
    Prefer frame contexts that already show report rows and have Cognos viewer runtime.
    This avoids calling JS export APIs in a wrong frame (which can yield empty/header-only export).
    """
    probe_script = """
const hasViewer = !!(window.oCV_NS_ && window.oCV_NS_.getRV);
const rows = (document.querySelectorAll('#CVReport_NS_ table tr, table tr') || []).length;
const w = document.getElementById('CVWait_NS_') || document.querySelector('#CVWait_NS_, .inlineWaitPage');
let waiting = false;
if (w) {
  const st = window.getComputedStyle(w);
  waiting = !!st && st.display !== 'none' && st.visibility !== 'hidden' && w.offsetWidth > 0 && w.offsetHeight > 0;
}
return [hasViewer, rows, waiting];
"""
    scored: List[Tuple[int, Tuple[int, ...]]] = []
    seen: set[Tuple[int, ...]] = set()
    for path in iter_frame_paths(driver, max_depth=max_depth):
        if path in seen:
            continue
        seen.add(path)
        if not switch_to_frame_path(driver, path):
            continue
        try:
            has_viewer, rows, waiting = driver.execute_script(probe_script)
        except WebDriverException:
            continue
        score = int(rows or 0)
        if bool(has_viewer):
            score += 10000
        if bool(waiting):
            score -= 5000
        scored.append((score, path))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [p for _s, p in scored]


def run_report_by_js(driver: webdriver.Edge) -> bool:
    script = """
try {
  if (typeof getProcess === "function") { getProcess(); return true; }
} catch (e) {}
try {
  if (window.oCV_NS_ && window.oCV_NS_.getRV && typeof window.oCV_NS_.getRV().RunReport === "function") {
    window.oCV_NS_.getRV().RunReport();
    return true;
  }
} catch (e) {}
return false;
"""
    preferred = preferred_viewer_frame_paths(driver, max_depth=3)
    if not preferred:
        preferred = list(iter_frame_paths(driver, max_depth=3))
    for path in preferred:
        if not switch_to_frame_path(driver, path):
            continue
        try:
            ok = driver.execute_script(script)
            if ok:
                return True
        except WebDriverException:
            continue
    return False


def export_csv_by_js(driver: webdriver.Edge) -> bool:
    script = """
try {
  if (typeof viewReport === "function") {
    viewReport('CSV');
    return true;
  }
} catch (e) {}
try {
  if (typeof window.viewReport === "function") {
    window.viewReport('CSV');
    return true;
  }
} catch (e) {}
try {
  if (window.oCV_NS_ && window.oCV_NS_.getRV && typeof window.oCV_NS_.getRV().viewReport === "function") {
    window.oCV_NS_.getRV().viewReport('CSV');
    return true;
  }
} catch (e) {}
return false;
"""
    preferred = preferred_viewer_frame_paths(driver, max_depth=3)
    if not preferred:
        preferred = list(iter_frame_paths(driver, max_depth=3))
    for path in preferred:
        if not switch_to_frame_path(driver, path):
            continue
        try:
            ok = driver.execute_script(script)
            if ok:
                return True
        except WebDriverException:
            continue
    return False


def set_download_behavior(driver: webdriver.Edge, download_dir: pathlib.Path) -> None:
    payload = {"behavior": "allow", "downloadPath": str(download_dir)}
    for cmd in ("Browser.setDownloadBehavior", "Page.setDownloadBehavior"):
        try:
            driver.execute_cdp_cmd(cmd, payload)
            return
        except WebDriverException:
            continue


def snapshot_csv_files(download_dir: pathlib.Path) -> Dict[pathlib.Path, int]:
    result: Dict[pathlib.Path, int] = {}
    for p in download_dir.glob("*.csv"):
        try:
            result[p] = p.stat().st_size
        except OSError:
            continue
    return result


def snapshot_non_csv_files(download_dir: pathlib.Path) -> set[pathlib.Path]:
    patterns = ("*.xls", "*.xlsx", "*.xml", "*.pdf", "*.txt")
    found: set[pathlib.Path] = set()
    for pat in patterns:
        for p in download_dir.glob(pat):
            found.add(p)
    return found


def parse_text_table_file(path: pathlib.Path) -> Optional[List[List[str]]]:
    raw = path.read_bytes()
    decodings = ("utf-16", "utf-16le", "utf-8-sig", "utf-8")
    text = ""
    for enc in decodings:
        try:
            text = raw.decode(enc)
            break
        except Exception:
            continue
    if not text:
        return None
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(lines) < 2:
        return None
    delim = "\t" if "\t" in lines[0] else ","
    rows: List[List[str]] = []
    reader = csv.reader(lines, delimiter=delim)
    for row in reader:
        if any((c or "").strip() for c in row):
            rows.append([str(c).strip() for c in row])
    if len(rows) < 2:
        return None
    return rows


def capture_csv_from_side_exports(
    download_dir: pathlib.Path,
    before_non_csv: set[pathlib.Path],
    target_name: str,
) -> Optional[pathlib.Path]:
    candidates = sorted(snapshot_non_csv_files(download_dir) - before_non_csv, key=lambda p: p.stat().st_mtime)
    for p in candidates:
        if p.suffix.lower() not in (".xls", ".txt", ".xml"):
            continue
        try:
            rows = parse_text_table_file(p)
        except OSError:
            continue
        if not rows:
            continue
        out = download_dir / target_name
        with out.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            for r in rows:
                writer.writerow(r)
        return out
    return None


def has_temp_download(download_dir: pathlib.Path) -> bool:
    temp_exts = ("*.crdownload", "*.tmp", "*.part")
    for pattern in temp_exts:
        if any(download_dir.glob(pattern)):
            return True
    return False


def wait_for_new_csv(
    download_dir: pathlib.Path,
    before: Dict[pathlib.Path, int],
    timeout_sec: int,
) -> Optional[pathlib.Path]:
    deadline = time.time() + timeout_sec
    last: Optional[pathlib.Path] = None
    last_size = -1
    stable_ticks = 0
    while time.time() < deadline:
        now = snapshot_csv_files(download_dir)
        candidates = [p for p in now.keys() if p not in before]
        if candidates:
            latest = max(candidates, key=lambda x: x.stat().st_mtime)
            size = now.get(latest, -1)
            if latest == last and size == last_size and size > 0 and not has_temp_download(download_dir):
                stable_ticks += 1
            else:
                stable_ticks = 0
            last = latest
            last_size = size
            if stable_ticks >= 2:
                return latest
        time.sleep(1.0)
    return None


def looks_like_csv(text: str) -> bool:
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return False
    head = lines[0]
    return ("," in head) or ("\t" in head)


NO_DATA_MARKERS = (
    "\u6ca1\u6709\u53ef\u7528\u6570\u636e",
    "no data available",
    "no data",
)


def contains_no_data_text(text: str) -> bool:
    t = (text or "").strip().lower()
    if not t:
        return False
    for m in NO_DATA_MARKERS:
        if m.lower() in t:
            return True
    return False


def has_no_data_anywhere(driver: webdriver.Edge) -> bool:
    for h in list(driver.window_handles):
        try:
            driver.switch_to.window(h)
        except WebDriverException:
            continue
        for path in iter_frame_paths(driver, max_depth=4):
            if not switch_to_frame_path(driver, path):
                continue
            try:
                text = get_page_text(driver, limit=4000)
            except WebDriverException:
                continue
            if contains_no_data_text(text):
                return True
    return False


def report_is_large_grain(report_name: str) -> bool:
    return "\u5c0f\u533a" in (report_name or "")


def pick_city_for_report(report_name: str, default_city: str, city_all: str, city_all_keywords_raw: str) -> str:
    name = (report_name or "").strip()
    keywords = [k.strip() for k in (city_all_keywords_raw or "").split(";") if k.strip()]
    if any(k in name for k in keywords):
        return city_all
    return default_city


def count_csv_rows(path: pathlib.Path) -> int:
    """
    Return parsed row count (including header) for CSV-like files.
    """
    try:
        with path.open("r", encoding="utf-8-sig", errors="ignore", newline="") as f:
            return sum(1 for _ in csv.reader(f))
    except Exception:
        try:
            with path.open("r", encoding="utf-8-sig", errors="ignore") as f:
                return sum(1 for _ in f)
        except Exception:
            return -1


def get_page_text(driver: webdriver.Edge, limit: int = 6000) -> str:
    chunks: List[str] = []
    try:
        if driver.title:
            chunks.append(driver.title)
    except WebDriverException:
        pass
    try:
        body = driver.find_element(By.TAG_NAME, "body").text or ""
        if body:
            chunks.append(body)
    except WebDriverException:
        pass
    text = "\n".join(chunks).strip()
    return text[:limit]


def is_export_dialog_text(text: str) -> bool:
    normalized = (text or "").lower()
    return any(k.lower() in normalized for k in EXPORT_DIALOG_KEYWORDS)


def resolve_export_dialogs(driver: webdriver.Edge) -> bool:
    handled = False
    handles = list(driver.window_handles)
    for h in handles:
        try:
            driver.switch_to.window(h)
            text = get_page_text(driver)
            if not is_export_dialog_text(text):
                continue
            action_done = False
            for action in EXPORT_DIALOG_ACTIONS:
                if try_click_by_text_js(driver, action):
                    action_done = True
                    handled = True
                    time.sleep(0.4)
                    break
            if not action_done and len(driver.window_handles) > 1:
                try:
                    driver.close()
                    handled = True
                except WebDriverException:
                    pass
        except WebDriverException:
            continue
    return handled


def focus_best_report_window(driver: webdriver.Edge) -> None:
    best_handle: Optional[str] = None
    best_score = -10**9
    for h in list(driver.window_handles):
        try:
            driver.switch_to.window(h)
            url = (driver.current_url or "").lower()
            text = get_page_text(driver, limit=3000).lower()
            score = 0
            if is_export_dialog_text(text):
                score -= 5000
            if "cognosviewer" in url:
                score += 500
            if "csv" in url:
                score += 300
            try:
                rows = int(
                    driver.execute_script(
                        "return (document.querySelectorAll('table tr') || []).length || 0;"
                    )
                )
            except WebDriverException:
                rows = 0
            score += rows
            if contains_no_data_text(text):
                score += 50
            if score > best_score:
                best_score = score
                best_handle = h
        except WebDriverException:
            continue
    if best_handle is not None:
        try:
            driver.switch_to.window(best_handle)
        except WebDriverException:
            pass


def capture_csv_from_browser(
    driver: webdriver.Edge,
    download_dir: pathlib.Path,
    target_name: str,
    handle_hint: Optional[Sequence[str]] = None,
) -> Optional[pathlib.Path]:
    seen = set()
    inspect_handles: List[str] = []
    if handle_hint:
        for h in handle_hint:
            if h not in seen:
                inspect_handles.append(h)
                seen.add(h)
    for h in list(driver.window_handles):
        if h not in seen:
            inspect_handles.append(h)
            seen.add(h)
    for h in inspect_handles:
        try:
            driver.switch_to.window(h)
            time.sleep(0.8)
            url = ""
            try:
                url = (driver.current_url or "").lower()
            except WebDriverException:
                pass
            content_type = ""
            try:
                content_type = str(driver.execute_script("return document.contentType || '';")).lower()
            except WebDriverException:
                pass
            body_text = ""
            try:
                body_text = driver.find_element(By.TAG_NAME, "body").text
            except WebDriverException:
                pass
            pre_text = ""
            try:
                pre_text = driver.execute_script(
                    "const p=document.querySelector('pre'); return p ? (p.innerText || p.textContent || '') : '';"
                ) or ""
            except WebDriverException:
                pass
            csv_text = pre_text if looks_like_csv(pre_text) else body_text
            if ("csv" in content_type) or ("csv" in url) or looks_like_csv(csv_text):
                out = download_dir / target_name
                out.write_text(csv_text, encoding="utf-8")
                return out
        except WebDriverException:
            continue
    return None


def capture_table_as_csv_from_browser(
    driver: webdriver.Edge,
    download_dir: pathlib.Path,
    target_name: str,
) -> Optional[pathlib.Path]:
    table_extract_script = """
const root = document.querySelector("#CVReport_NS_") || document.body;
const tables = Array.from(root.querySelectorAll("table"));
let bestRows = [];
let bestScore = 0;
for (const t of tables) {
  const rows = Array.from(t.querySelectorAll("tr")).map((tr) => {
    return Array.from(tr.querySelectorAll("th,td")).map((td) => {
      return (td.innerText || td.textContent || "").replace(/\\s+/g, " ").trim();
    });
  }).filter((r) => r.some((x) => x));
  const maxCols = rows.reduce((acc, r) => Math.max(acc, r.length), 0);
  if (maxCols < 8) {
    continue;
  }
  const headText = rows.slice(0, 6).map((r) => r.join(" ")).join(" ");
  let score = rows.reduce((acc, r) => acc + r.length, 0);
  if (headText.includes("\u65f6\u95f4") && headText.includes("\u5730\u5e02")) score += 50000;
  if (headText.includes("\u9875\u9762\u603b\u5355\u636e")) score += 50000;
  if (score > bestScore) {
    bestScore = score;
    bestRows = rows;
  }
}
return bestRows;
"""
    for h in list(driver.window_handles):
        try:
            driver.switch_to.window(h)
            text = get_page_text(driver, limit=4000)
            if is_export_dialog_text(text):
                continue
            rows = driver.execute_script(table_extract_script)
            if not rows or not isinstance(rows, list):
                continue
            cleaned_rows: List[List[str]] = []
            for r in rows:
                if not isinstance(r, list):
                    continue
                vals = [str(x).strip() if x is not None else "" for x in r]
                joined = " ".join(vals)
                if not joined.strip():
                    continue
                if "IBM Cognos Viewer" in joined or "\u4fdd\u7559\u6b64\u7248\u672c" in joined:
                    continue
                if len(vals) == 1 and len(vals[0]) > 800:
                    continue
                cleaned_rows.append(vals)

            header_idx = -1
            for i, row in enumerate(cleaned_rows):
                if len(row) < 20:
                    continue
                if max((len(c) for c in row), default=0) > 64:
                    continue
                joined = "|".join(row)
                if ("\u65f6\u95f4" in joined) and ("\u5730\u5e02" in joined) and ("\u5c0f\u533a" in joined):
                    header_idx = i
                    break
            if header_idx >= 0:
                table_rows = cleaned_rows[header_idx:]
                header = table_rows[0]
                min_cols = max(4, len(header) // 3)
                compact_rows: List[List[str]] = [header]
                for row in table_rows[1:]:
                    if len(row) >= min_cols:
                        compact_rows.append(row)
                cleaned_rows = compact_rows

            row_count = len(cleaned_rows)
            col_count = max((len(r) for r in cleaned_rows), default=0)
            if row_count < 1 or col_count < 1:
                continue
            out = download_dir / target_name
            with out.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                for r in cleaned_rows:
                    writer.writerow(r)
            return out
        except WebDriverException:
            continue
    return None


def has_report_table(driver: webdriver.Edge) -> bool:
    script = """
const root = document.querySelector("#CVReport_NS_") || document.body;
const rows = Array.from(root.querySelectorAll("table tr"));
for (const tr of rows) {
  const t = (tr.innerText || tr.textContent || "").replace(/\\s+/g, " ").trim();
  if (t.includes("\u65f6\u95f4") && t.includes("\u5730\u5e02") && t.includes("\u5c0f\u533a")) return true;
}
return false;
"""
    for h in list(driver.window_handles):
        try:
            driver.switch_to.window(h)
            text = get_page_text(driver, limit=2000)
            if is_export_dialog_text(text):
                continue
            if bool(driver.execute_script(script)):
                return True
        except WebDriverException:
            continue
    return False


def has_wide_result_table_in_context(driver: webdriver.Edge) -> bool:
    script = """
const root = document.querySelector("#CVReport_NS_") || document.body;
const tables = Array.from(root.querySelectorAll("table"));
for (const t of tables) {
  const rows = Array.from(t.querySelectorAll("tr"));
  if (rows.length < 2) continue;
  let maxCols = 0;
  for (const tr of rows.slice(0, 40)) {
    const cols = tr.querySelectorAll("th,td").length;
    if (cols > maxCols) maxCols = cols;
  }
  if (maxCols >= 6) return true;
}
return false;
"""
    try:
        return bool(driver.execute_script(script))
    except WebDriverException:
        return False


def is_wait_overlay_visible_in_context(driver: webdriver.Edge) -> bool:
    script = """
const n = document.getElementById('CVWait_NS_') || document.querySelector('#CVWait_NS_, .inlineWaitPage');
if (!n) return false;
const st = window.getComputedStyle(n);
if (!st) return false;
return st.display !== 'none' && st.visibility !== 'hidden' && n.offsetHeight > 0 && n.offsetWidth > 0;
"""
    try:
        return bool(driver.execute_script(script))
    except WebDriverException:
        return False


def wait_for_report_ready(driver: webdriver.Edge, timeout_sec: int) -> bool:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        resolve_export_dialogs(driver)
        focus_best_report_window(driver)
        ready = False
        for path in iter_frame_paths(driver, max_depth=3):
            if not switch_to_frame_path(driver, path):
                continue
            if is_wait_overlay_visible_in_context(driver):
                continue
            text = get_page_text(driver, limit=5000)
            if contains_no_data_text(text):
                return True
            if has_report_table(driver) or has_wide_result_table_in_context(driver):
                ready = True
                break
            try:
                rows = int(
                    driver.execute_script(
                        "return (document.querySelectorAll('#CVReport_NS_ table tr, table tr') || []).length || 0;"
                    )
                )
            except WebDriverException:
                rows = 0
            # Last resort for non-standard layouts; avoid matching prompt form rows.
            if rows >= 12:
                ready = True
                break
        if ready:
            return True
        time.sleep(0.8)
    return False


def wait_for_csv_result(
    driver: webdriver.Edge,
    download_dir: pathlib.Path,
    before: Dict[pathlib.Path, int],
    before_non_csv: set[pathlib.Path],
    timeout_sec: int,
    target_name: str,
    handle_hint: Optional[Sequence[str]] = None,
) -> Tuple[Optional[pathlib.Path], Optional[pathlib.Path]]:
    deadline = time.time() + timeout_sec
    last: Optional[pathlib.Path] = None
    last_size = -1
    stable_ticks = 0

    while time.time() < deadline:
        now = snapshot_csv_files(download_dir)
        candidates = [p for p in now.keys() if p not in before]
        if candidates:
            latest = max(candidates, key=lambda x: x.stat().st_mtime)
            size = now.get(latest, -1)
            if latest == last and size == last_size and size > 0 and not has_temp_download(download_dir):
                stable_ticks += 1
            else:
                stable_ticks = 0
            last = latest
            last_size = size
            if stable_ticks >= 2:
                return latest, None

        resolve_export_dialogs(driver)
        focus_best_report_window(driver)

        side_csv = capture_csv_from_side_exports(
            download_dir=download_dir,
            before_non_csv=before_non_csv,
            target_name=target_name,
        )
        if side_csv is not None:
            return None, side_csv

        captured = capture_csv_from_browser(
            driver=driver,
            download_dir=download_dir,
            target_name=target_name,
            handle_hint=handle_hint,
        )
        if captured is not None:
            return None, captured
        time.sleep(1.0)

    return None, None


def close_extra_windows(driver: webdriver.Edge, keep_handles: Sequence[str]) -> None:
    keep = set(keep_handles)
    current: Optional[str] = None
    try:
        current = driver.current_window_handle
    except WebDriverException:
        pass

    for h in list(driver.window_handles):
        if h in keep:
            continue
        try:
            driver.switch_to.window(h)
            driver.close()
        except WebDriverException:
            continue

    if current in keep:
        try:
            driver.switch_to.window(current)
            return
        except WebDriverException:
            pass

    for h in keep_handles:
        try:
            driver.switch_to.window(h)
            return
        except WebDriverException:
            continue


def ensure_unique_path(path: pathlib.Path) -> pathlib.Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    i = 1
    while True:
        candidate = parent / f"{stem}_{i}{suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def remove_file_quietly(path: Optional[pathlib.Path]) -> None:
    if path is None:
        return
    try:
        if path.exists():
            path.unlink()
    except OSError:
        pass


def trigger_run_and_wait(driver: webdriver.Edge, timeout_sec: int, idx: int) -> None:
    # First try visible "Run" controls, then JS API fallback provided by Cognos page.
    ran = click_first_anywhere(driver, RUN_BUTTON_SELECTORS, timeout_sec=3, visible=True)
    if not ran:
        ran = click_first_anywhere(
            driver,
            [(By.CSS_SELECTOR, "#search01"), (By.XPATH, "//*[@id='search01' or contains(@onclick,'getProcess')]")],
            timeout_sec=2,
            visible=True,
        )
    if not ran:
        run_report_by_js(driver)
    ready = wait_for_report_ready(driver, timeout_sec=max(12, timeout_sec))
    if not ready:
        log(f"[{idx}] Warning: report readiness wait timed out, continuing export.")


def run_export(args: argparse.Namespace) -> int:
    download_dir = pathlib.Path(args.download_dir).resolve()
    download_dir.mkdir(parents=True, exist_ok=True)
    log(f"Download dir: {download_dir}")
    log(f"Target date: {args.date}, city: {args.city}")

    urls: List[str] = list(args.urls or [])
    if args.urls_file:
        urls_file = pathlib.Path(args.urls_file).expanduser().resolve()
        if not urls_file.exists():
            raise FileNotFoundError(f"URLs file not found: {urls_file}")
        file_urls = load_urls_from_file(urls_file)
        if not file_urls:
            raise RuntimeError(f"No valid report URL found in urls file: {urls_file}")
        urls = file_urls
        log(f"URLs source: {urls_file} ({len(urls)} urls)")
    else:
        log(f"URLs source: args/default ({len(urls)} urls)")

    driver = build_driver(args, download_dir)
    results: List[pathlib.Path] = []
    try:
        set_download_behavior(driver, download_dir)

        for idx, url in enumerate(urls, start=1):
            log(f"[{idx}/{len(urls)}] Open report URL")
            driver.get(url)
            login_if_needed(driver, args.username, args.password, timeout_sec=args.timeout)

            report_name = get_report_name(driver, url, fallback_idx=idx)
            log(f"[{idx}] Report: {report_name}")

            city_for_report = pick_city_for_report(
                report_name=report_name,
                default_city=args.city,
                city_all=args.city_all,
                city_all_keywords_raw=args.city_all_keywords,
            )
            log(f"[{idx}] City selected: {city_for_report}")

            ok_date = set_date_or_month(driver, args.date, timeout_sec=args.timeout)
            ok_city = set_city(driver, city_for_report, timeout_sec=args.timeout)
            if (not ok_date) or (not ok_city):
                # Some reports render prompt controls a bit late; retry once.
                time.sleep(2.0)
                if not ok_date:
                    ok_date = set_date_or_month(driver, args.date, timeout_sec=max(8, args.timeout // 2))
                if not ok_city:
                    ok_city = set_city(driver, city_for_report, timeout_sec=max(8, args.timeout // 2))
            if not ok_date:
                log(f"[{idx}] Warning: date/month input-select not found")
            if not ok_city:
                log(f"[{idx}] Warning: city input/select not found")

            trigger_run_and_wait(driver, timeout_sec=args.timeout, idx=idx)

            safe_name = slugify(report_name)
            target_name = f"{idx:02d}_{safe_name}_{args.date}_{city_for_report}.csv"
            target_name = re.sub(r"[\\\\/:*?\"<>|]", "_", target_name)
            final_path = ensure_unique_path(download_dir / target_name)
            is_large_report = report_is_large_grain(report_name)
            max_export_retries = max(1, int(args.export_retries))
            saved_path: Optional[pathlib.Path] = None
            saved_note = ""
            last_error = "CSV export did not complete."

            for attempt in range(1, max_export_retries + 1):
                log(f"[{idx}] Export attempt {attempt}/{max_export_retries}")
                handles_before = list(driver.window_handles)
                before_files = snapshot_csv_files(download_dir)
                before_non_csv = snapshot_non_csv_files(download_dir)

                # Prefer menu click (human path), then JS API fallback.
                clicked_csv = click_csv_export_entry(driver)
                if not clicked_csv:
                    clicked_csv = export_csv_by_js(driver)
                if not clicked_csv:
                    last_error = "Could not trigger CSV export action."
                else:
                    downloaded, captured = wait_for_csv_result(
                        driver=driver,
                        download_dir=download_dir,
                        before=before_files,
                        before_non_csv=before_non_csv,
                        timeout_sec=args.download_timeout,
                        target_name=final_path.name,
                        handle_hint=handles_before,
                    )

                    candidate_path: Optional[pathlib.Path] = None
                    candidate_note = ""
                    if downloaded is not None:
                        candidate_path = downloaded
                        candidate_note = "download"
                    elif captured is not None:
                        candidate_path = captured
                        candidate_note = "csv capture"
                    else:
                        if args.allow_table_fallback and not is_large_report:
                            table_fallback = capture_table_as_csv_from_browser(driver, download_dir, final_path.name)
                            if table_fallback is not None:
                                candidate_path = table_fallback
                                candidate_note = "table fallback"
                        if candidate_path is None:
                            last_error = "CSV download/capture timeout."

                    if candidate_path is not None:
                        row_count = count_csv_rows(candidate_path)
                        if row_count >= 0:
                            data_rows = max(0, row_count - 1)
                            log(f"[{idx}] Export row count: {data_rows}")
                        else:
                            log(f"[{idx}] Export row count: unknown")

                        suspicious_small = (
                            is_large_report
                            and (not has_no_data_anywhere(driver))
                            and row_count >= 0
                            and row_count <= int(args.small_row_threshold)
                        )
                        if suspicious_small and attempt < max_export_retries:
                            log(
                                f"[{idx}] Suspicious small export ({max(0, row_count - 1)} rows), "
                                "rerun report and retry."
                            )
                            remove_file_quietly(candidate_path)
                        else:
                            target = final_path
                            if candidate_path.resolve() != final_path.resolve():
                                try:
                                    shutil.move(str(candidate_path), str(final_path))
                                except OSError:
                                    shutil.copy2(candidate_path, final_path)
                            saved_path = target
                            saved_note = candidate_note

                close_extra_windows(driver, keep_handles=handles_before)
                time.sleep(0.8)

                if not args.keep_side_files:
                    after_non_csv = snapshot_non_csv_files(download_dir)
                    for p in sorted(after_non_csv - before_non_csv):
                        remove_file_quietly(p)

                if saved_path is not None:
                    break
                if attempt < max_export_retries:
                    trigger_run_and_wait(driver, timeout_sec=args.timeout, idx=idx)

            if saved_path is None:
                fallback_hint = ""
                if is_large_report and not args.allow_table_fallback:
                    fallback_hint = " (table fallback disabled for \\u5c0f\\u533a reports by default)"
                raise TimeoutException(f"[{idx}] {last_error}{fallback_hint}")

            if saved_note == "download":
                log(f"[{idx}] Saved: {saved_path.name}")
            elif saved_note == "csv capture":
                log(f"[{idx}] Saved by CSV capture: {saved_path.name}")
            else:
                log(f"[{idx}] Saved by table fallback: {saved_path.name}")
            results.append(saved_path)

    finally:
        if args.no_attach:
            try:
                driver.quit()
            except Exception:
                pass
        else:
            # Attached mode should not kill user's existing browser process.
            try:
                driver.service.stop()
            except Exception:
                pass

    log("Done. Exported files:")
    for p in results:
        log(f"  - {p}")
    return 0


def main(argv: Sequence[str]) -> int:
    args = parse_args(argv)
    try:
        return run_export(args)
    except Exception as exc:
        log(f"ERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
