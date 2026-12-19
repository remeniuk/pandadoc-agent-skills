#!/usr/bin/env python3
"""Offline structural and design-rule checker for pandadoc-template-designer HTML outputs.

Usage:
    python3 check_template.py path/to/template.html [--direction <slug>]
"""
from __future__ import annotations

import argparse
import pathlib
import re
import string
import sys
from html.parser import HTMLParser

ALLOWED_FONTS = {
    "arial",
    "helvetica",
    "georgia",
    "times new roman",
    "times",
    "monospace",
    "sans-serif",
    "serif",
    "courier new",
    "courier",
    "ui-monospace",
    "menlo",
    "consolas",
}

BANNED_CLICHES = [
    r"\bin today'?s fast-paced\b",
    r"\bcutting-edge solution\b",
    r"\bbest-in-class\b",
    r"\bworld-class solution\b",
    r"\bsynergy\b",
    r"\blorem ipsum\b",
    r"\bTBD\b",
    r"\bTODO\b",
]

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]"
)

PRIVATE_CHECKS = [
    ("private_doc_id", re.compile(r"(?<![A-Za-z0-9_/.-])(?=[A-Za-z0-9]{22}(?![A-Za-z0-9_-]))(?=[^ ]*[a-z])(?=[^ ]*[A-Z])(?=[^ ]*[0-9])[A-Za-z0-9]{22}")),
    ("private_uuid", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)),
    ("private_app_link", re.compile(r"app\.pandadoc\.com/a/#/(documents|templates)", re.I)),
    ("private_home_path", re.compile(r"/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/")),
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOW_EMAIL_RE = re.compile(r"(noreply@|@example\.(com|org)|@users\.noreply\.github\.com|@[a-z0-9-]+\.example\b)", re.I)

CORE_TOKENS = {
    "[Client.Company]",
    "[Proposal.Date]",
    "[Fee.Total]",
    "[Sender.FirstName]",
    "[Sender.LastName]",
}


def _hex_to_rgb(h: str) -> tuple[int, int, int] | None:
    h = h.strip().lstrip("#")
    if len(h) == 3 and all(c in string.hexdigits for c in h):
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not all(c in string.hexdigits for c in h):
        return None
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rel_luminance(rgb: tuple[int, int, int]) -> float:
    def ch(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float | None:
    fg = _hex_to_rgb(fg_hex)
    bg = _hex_to_rgb(bg_hex)
    if not fg or not bg:
        return None
    l1, l2 = _rel_luminance(fg), _rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _parse_style(style: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in style.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


class _TemplateParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.th_count = 0
        self.facsimile_pages = 0
        self.fields: list[dict[str, str]] = []
        self._cur_field: dict[str, str] | None = None
        self._in_h2 = False
        self.h2_br_count = 0
        self.inline_contrast_failures: list[str] = []
        self.uppercase_token_violations: list[str] = []
        self._tag_stack: list[tuple[str, dict[str, str]]] = []
        self._in_style = False
        self._in_script = False
        self.visible_text_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        style_map = _parse_style(ad.get("style", ""))
        self._tag_stack.append((t, style_map))

        if t == "style":
            self._in_style = True
        elif t == "script":
            self._in_script = True
        elif t == "th":
            self.th_count += 1
        elif t == "h2":
            self._in_h2 = True
        elif t == "br" and self._in_h2:
            self.h2_br_count += 1

        if ad.get("data-ir", "").lower() == "facsimile":
            self.facsimile_pages += 1

        if "data-ir-field" in ad:
            self._cur_field = {
                "field": ad.get("data-ir-field", ""),
                "name": ad.get("data-ir-name", ""),
                "role": ad.get("data-ir-role", ""),
                "text": "",
            }
            self.fields.append(self._cur_field)

        fg = style_map.get("color", "")
        bg = style_map.get("background-color", style_map.get("background", ""))
        fs = style_map.get("font-size", "")
        m_fs = re.match(r"^(\d+(?:\.\d+)?)px$", fs)
        m_fg = re.search(r"#[0-9a-fA-F]{3,6}\b", fg)
        m_bg = re.search(r"#[0-9a-fA-F]{3,6}\b", bg)
        footer_neutrals = {"#7f868b", "#8c877c"}
        if m_fs and float(m_fs.group(1)) < 18.0 and m_fg and m_bg and m_fg.group(0).lower() not in footer_neutrals:
            ratio = contrast_ratio(m_fg.group(0), m_bg.group(0))
            if ratio is not None and ratio < 4.5:
                self.inline_contrast_failures.append(
                    f"<{t}> {m_fs.group(1)}px {m_fg.group(0)} on {m_bg.group(0)} = {ratio:.2f}:1 (< 4.5:1)"
                )

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "style":
            self._in_style = False
        elif t == "script":
            self._in_script = False
        elif t == "h2":
            self._in_h2 = False
        if self._tag_stack and self._tag_stack[-1][0] == t:
            self._tag_stack.pop()
        if self._cur_field is not None and t in ("div", "span", "td", "p"):
            self._cur_field = None

    def handle_data(self, data: str) -> None:
        if self._cur_field is not None:
            self._cur_field["text"] += data
        if not self._in_style and not self._in_script:
            self.visible_text_chunks.append(data)
            if re.search(r"\[[A-Z][A-Za-z0-9_.]+\]", data):
                for _, sm in self._tag_stack:
                    if sm.get("text-transform", "").lower() == "uppercase":
                        self.uppercase_token_violations.append(data.strip()[:60])
                        break


def check_html(html: str, direction: str | None = None) -> tuple[list[tuple[str, str]], list[str]]:
    """Return (failures, warnings). Each failure is (rule_id, message)."""
    failures: list[tuple[str, str]] = []
    warnings: list[str] = []

    if not re.search(r"@page\s*\{[^}]*size\s*:\s*A4", html, re.I):
        failures.append(("page_a4", "Missing '@page { size: A4; }' declaration"))

    if "794px" not in html or "1123px" not in html:
        failures.append(("facsimile_dimensions", "Missing 794px x 1123px facsimile page dimensions"))

    parser = _TemplateParser()
    parser.feed(html)

    if parser.facsimile_pages < 2:
        failures.append(("facsimile_count", f"Expected at least 2 facsimile pages (data-ir=\"facsimile\"), found {parser.facsimile_pages}"))

    if parser.th_count > 0:
        failures.append(("no_th", f"Found {parser.th_count} <th> element(s); PandaDoc adds grey fill to <th> — use styled <td class=\"hd\"> instead"))

    if parser.h2_br_count > 0:
        failures.append(("no_h2_br", f"Found {parser.h2_br_count} <br> tag(s) inside <h2>; PandaDoc turns <br> in flow <h2> into a space — use a styled <p>"))

    if re.search(r"@font-face|fonts\.googleapis\.com", html, re.I):
        failures.append(("allowed_fonts", "External/custom web fonts (@font-face / Google Fonts) are not supported"))
    for m in re.finditer(r"font-family\s*:\s*([^;}\"]+)", html, re.I):
        fam_list = [f.strip().strip("'\"").lower() for f in m.group(1).split(",") if f.strip()]
        bad = [f for f in fam_list if f not in ALLOWED_FONTS]
        if bad:
            failures.append(("allowed_fonts", f"Disallowed font-family value(s): {', '.join(bad)}"))

    tokens = set(re.findall(r"\[[A-Z][A-Za-z0-9_.]+\]", html))
    if len(tokens) < 10:
        failures.append(("tokens_min", f"Expected at least 10 distinct [Token] variables, found {len(tokens)}"))
    missing_core = sorted(CORE_TOKENS - tokens)
    if missing_core:
        failures.append(("tokens_core", f"Missing core token(s): {', '.join(missing_core)}"))
    if parser.uppercase_token_violations:
        failures.append(("token_uppercase", f"[Token] inside text-transform:uppercase: {parser.uppercase_token_violations[0]}"))

    role_fields: dict[str, set[str]] = {"Client": set(), "Sender": set()}
    for f in parser.fields:
        r = f["role"]
        kind = f["field"].lower()
        name = f["name"].lower()
        if r in role_fields:
            if kind == "signature":
                role_fields[r].add("signature")
            elif kind == "date":
                role_fields[r].add("date")
            elif kind == "text":
                if "name" in name:
                    role_fields[r].add("name")
                elif "title" in name:
                    role_fields[r].add("title")
        if kind == "date" and f["text"].strip().lower() == "date":
            failures.append(("date_placeholder", f"Date field '{f['name']}' uses bare 'Date' placeholder (clips to 'D.'); use 'Date signed'"))

    for role in ("Client", "Sender"):
        missing = sorted({"signature", "name", "title", "date"} - role_fields[role])
        if missing:
            failures.append(("acceptance_fields", f"Role '{role}' missing acceptance field(s): {', '.join(missing)}"))

    for msg in parser.inline_contrast_failures:
        failures.append(("wcag_contrast", msg))

    visible = " ".join(parser.visible_text_chunks)
    for rx in BANNED_CLICHES:
        m = re.search(rx, visible, re.I)
        if m:
            failures.append(("banned_cliche", f"Banned cliché or placeholder text found: '{m.group(0)}'"))
    if EMOJI_RE.search(visible):
        failures.append(("no_emoji", "Emoji character found in template text"))

    for label, rx in PRIVATE_CHECKS:
        m = rx.search(html)
        if m:
            failures.append((label, f"Private-looking value ({label}): {m.group(0)[:16]}..."))
    for m in EMAIL_RE.finditer(html):
        if not ALLOW_EMAIL_RE.search(m.group(0)):
            failures.append(("private_email", f"Non-example email address found: {m.group(0)}"))

    if direction:
        if direction == "blueprint-sheet" and re.search(r"font-family\s*:[^;}\"]*georgia", html, re.I):
            failures.append(("direction_rule", "blueprint-sheet forbids serif fonts (Georgia)"))
        elif direction == "swiss-timetable" and re.search(r"font-family\s*:[^;}\"]*(georgia|monospace)", html, re.I):
            failures.append(("direction_rule", "swiss-timetable forbids serif and monospace fonts"))
        elif direction == "signal-console" and not re.search(r"monospace", html, re.I):
            failures.append(("direction_rule", "signal-console requires monospace typography"))
        elif direction == "counsels-brief" and re.search(r"background(?:-color)?\s*:\s*#12181f", html, re.I):
            failures.append(("direction_rule", "counsels-brief uses paper ground only (no dark ground)"))

    for m in re.finditer(r"<table\b.*?</table>", html, re.S | re.I):
        if re.search(r"<svg\b", m.group(0), re.I):
            warnings.append("SVG found inside <table>; PandaDoc pulls SVGs out of table cells (prefer filled cells or SVG outside table)")
            break

    return failures, warnings


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Check a pandadoc-template-designer HTML file.")
    ap.add_argument("html_file", type=pathlib.Path)
    ap.add_argument("--direction", default=None, help="Optional direction slug (e.g. blueprint-sheet)")
    args = ap.parse_args(argv)

    html = args.html_file.read_text(encoding="utf-8")
    failures, warnings = check_html(html, direction=args.direction)

    for w in warnings:
        print(f"WARN  {args.html_file.name}: {w}")
    if failures:
        for rule_id, msg in failures:
            print(f"FAIL  {args.html_file.name} [{rule_id}]: {msg}")
        return 1
    print(f"PASS  {args.html_file.name} ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
