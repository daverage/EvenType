"""Summarize the archived FontBakery HTML without changing it."""
from collections import Counter, defaultdict
from pathlib import Path
import re

from bs4 import BeautifulSoup


for path in sorted(Path("GoogleFonts/documentation").glob("fontbakery-report*.html")):
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    first_table = soup.find("table")
    header, totals, *_ = first_table.find_all("tr")
    summary = {cell.get_text(strip=True).split()[-1]: int(value.get_text(strip=True))
               for cell, value in zip(header.find_all("th"), totals.find_all("td"), strict=True)}
    version = next((p.get_text(strip=True) for p in soup.find_all("p")
                    if p.get_text(strip=True).startswith("FontBakery version:")), "Version not recorded")
    print(f"\n{path}\n{version}\n{summary}")
    checks = defaultdict(Counter)
    current_check = None
    for node in soup.find_all(class_=["check__idlabel", "details_item"]):
        if "check__idlabel" in node.get("class", []):
            match = re.search(r"FontBakeryCheck:([^>]+)", node.get_text())
            current_check = match.group(1) if match else node.get_text(strip=True)
            continue
        indicator = node.select_one(".details_indicator")
        if indicator and current_check:
            status = indicator.get_text(strip=True).split()[-1]
            if status in {"ERROR", "FAIL", "FATAL", "WARN"}:
                description = node.select_one(".details_text").get_text(" ", strip=True)
                code = re.search(r"\[code: ([^\]]+)\]", description)
                checks[current_check][(status, code.group(1) if code else "no-code")] += 1
    for check, counts in sorted(checks.items()):
        print(f"  {check}: " + ", ".join(f"{status}/{code} × {count}"
                                         for (status, code), count in sorted(counts.items())))
