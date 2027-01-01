#!/usr/bin/env python3
"""Generate Monkeytype-inspired SVG assets for the parth-3010 GitHub profile.

Zero third-party dependencies (standard library only).

Outputs into ../assets:
  banner.svg   - dark profile hero (typing-caret wordmark + terminal card)
  stats.svg    - results-style stat readouts + language charts
  icon-ai.svg / icon-tools.svg / icon-web.svg - section icons

Data comes from the GitHub API when reachable (set GITHUB_TOKEN for a
higher rate limit); otherwise a bundled snapshot keeps output valid.

Run:  python tools/generate_assets.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

OWNER = "parth-3010"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Curated facts published on https://parth-3010.github.io/
ORIGINAL_PROJECTS = 13
LIVE_DEMOS = 8
UNIT_TESTS = 189

# Fallback snapshot captured from the GitHub API on 2027-01-01.
FALLBACK = {
    "repo_count": 19,
    "primary": {"JavaScript": 9, "Python": 7, "HTML": 2, "Jupyter Notebook": 1},
    "bytes": {
        "Jupyter Notebook": 327724,
        "JavaScript": 288729,
        "Python": 247965,
        "CSS": 98611,
        "HTML": 95084,
        "Dockerfile": 1731,
    },
}

# ---------------------------------------------------------------------------
# Monkeytype "Trance" theme tokens
# Exact base values from monkeytypegame/monkeytype:
#   frontend/src/ts/constants/themes.ts -> trance
#   signature pink <-> blue cycle from frontend/static/themes/trance.css
# ---------------------------------------------------------------------------

BG = "#00021b"        # trance bg: deep navy-black
SURFACE = "#0b1233"   # lifted card surface (between bg and subAlt)
PANEL = "#18214c"     # trance subAlt: inset panels / tracks
LINE = "#26326b"      # hairline borders (derived from the indigo scale)
GRID = "#1c2756"      # chart grid lines
DOT = "#3c4c79"       # trance sub: window dots / decorative
TEXT = "#ffffff"      # trance text
TEXT2 = "#dfe6ff"     # slightly dimmed white
MUTED = "#93a3dd"     # readable labels (sub #3c4c79 brightened for contrast)
FAINT = "#6b7bb0"     # faint mono labels
ACCENT = "#e51376"    # trance main / caret: hot pink
BLUE = "#0e77ee"      # trance signature cycle blue
TEAL = "#02d3b0"      # trance error / mint accent

# Cool-neon chart palette tuned to the Trance navy + pink/blue identity.
LANG_COLORS = {
    "JavaScript": "#e51376",      # hot pink
    "Python": "#0e77ee",          # electric blue
    "HTML": "#02d3b0",            # mint
    "CSS": "#57c7ff",             # cyan
    "Jupyter Notebook": "#a06bff",  # violet
    "Dockerfile": "#5a6aa0",      # slate indigo
    "Other": "#3c4c79",
}

SANS = "'Segoe UI', system-ui, -apple-system, Roboto, Helvetica, Arial, sans-serif"
MONO = "'Roboto Mono', ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"


def esc(value) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def t(x, y, content, size=14, fill=TEXT, weight=400, family=SANS,
      anchor="start", spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing is not None else ""
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
        f'font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}"{ls}>{esc(content)}</text>'
    )


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


def _get(url: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-assets"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_data() -> dict:
    try:
        repos = _get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner")
        repos = [r for r in repos if not r.get("fork")]
        primary: Counter = Counter()
        bytes_total: Counter = Counter()
        for repo in repos:
            primary[repo.get("language") or "Other"] += 1
            try:
                langs = _get(f"https://api.github.com/repos/{OWNER}/{repo['name']}/languages")
            except Exception:
                langs = {}
            for lang, size in langs.items():
                bytes_total[lang] += size
        if not bytes_total:
            raise RuntimeError("empty language payload")
        return {
            "repo_count": len(repos),
            "primary": dict(primary),
            "bytes": dict(bytes_total),
        }
    except Exception as exc:
        print(f"[generate_assets] API unavailable ({exc}); using snapshot.")
        return {
            "repo_count": FALLBACK["repo_count"],
            "primary": dict(FALLBACK["primary"]),
            "bytes": dict(FALLBACK["bytes"]),
        }


# ---------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------


def banner_svg() -> str:
    W, H = 1200, 300

    principles = [
        "local-first by default",
        "stdlib first, no fluff",
        "tests + ci on every repo",
        "mit licensed, always",
    ]
    lines = []
    for i, item in enumerate(principles):
        y = 142 + i * 24
        lines.append(
            f'<text x="832" y="{y}" font-family="{MONO}" font-size="13.5" '
            f'font-weight="700" fill="{ACCENT}">&gt;</text>'
        )
        lines.append(t(854, y, item, 13.5, TEXT2, 500, MONO))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Parth - developer profile">
  <style>
    .caret {{ animation: blink 1.15s steps(1) infinite, tranceFill 5s linear infinite; }}
    .trance {{ animation: tranceFill 5s linear infinite; }}
    @keyframes blink {{ 0%, 55% {{ opacity: 1; }} 56%, 100% {{ opacity: 0; }} }}
    @keyframes tranceFill {{ 0%, 100% {{ fill: #e51376; }} 50% {{ fill: #0e77ee; }} }}
    @media (prefers-reduced-motion: reduce) {{ .caret, .trance {{ animation: none; }} }}
  </style>

  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{BG}" stroke="{LINE}" stroke-width="1.5"/>

  <!-- eyebrow -->
  <rect class="trance" x="56" y="44" width="10" height="10" rx="2.5" fill="{ACCENT}"/>
  {t(76, 54, "PARTH-3010  /  GITHUB PROFILE", 12.5, MUTED, 700, MONO, spacing=2.2)}
  {t(1144, 54, "EST. 2026  ·  MIT", 12, FAINT, 600, MONO, anchor="end", spacing=1.2)}

  <!-- wordmark with typing caret -->
  <text x="54" y="150" font-family="{MONO}" font-size="84" font-weight="700" letter-spacing="-2" fill="{TEXT}">Parth<tspan class="caret" dx="10" font-weight="400" fill="{ACCENT}">|</tspan></text>

  <!-- tagline -->
  {t(56, 196, "Practical AI & developer tools and small local-first", 18.5, "#aab8ec", 500, SANS)}
  {t(56, 224, "web apps — in Python and JavaScript, with zero fluff.", 18.5, "#aab8ec", 500, SANS)}

  <!-- one-line fact strip -->
  <text x="56" y="268" font-family="{MONO}" font-size="13.5">
    <tspan font-weight="700" fill="{TEXT}">13</tspan><tspan fill="{MUTED}"> projects</tspan>
    <tspan fill="{ACCENT}">   ·   </tspan>
    <tspan font-weight="700" fill="{TEXT}">8</tspan><tspan fill="{MUTED}"> live demos</tspan>
    <tspan fill="{ACCENT}">   ·   </tspan>
    <tspan font-weight="700" fill="{TEXT}">189</tspan><tspan fill="{MUTED}"> tests</tspan>
    <tspan fill="{ACCENT}">   ·   </tspan>
    <tspan font-weight="700" fill="{TEXT}">19</tspan><tspan fill="{MUTED}"> repos</tspan>
    <tspan fill="{ACCENT}">   ·   </tspan>
    <tspan fill="{MUTED}">0 API keys</tspan>
  </text>

  <!-- principles terminal card -->
  <rect x="812" y="78" width="332" height="158" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="1.2"/>
  <circle cx="832" cy="100" r="4" fill="{DOT}"/>
  <circle cx="847" cy="100" r="4" fill="{DOT}"/>
  <circle cx="862" cy="100" r="4" fill="{DOT}"/>
  {t(878, 104, "principles.txt", 11.5, FAINT, 600, MONO)}
  <line x1="828" y1="118" x2="1128" y2="118" stroke="{LINE}" stroke-width="1"/>
  {chr(10).join("  " + line for line in lines)}
</svg>
'''


# ---------------------------------------------------------------------------
# Stats dashboard
# ---------------------------------------------------------------------------


def stats_svg(data: dict) -> str:
    W, H = 1200, 652
    primary = data["primary"]
    bytes_map = data["bytes"]
    repo_count = data["repo_count"]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Profile statistics and language charts">',
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{SURFACE}" stroke="{LINE}" stroke-width="1.5"/>',
        # header
        f'<rect class="trance" x="40" y="34" width="26" height="4" rx="2" fill="{ACCENT}"/>',
        t(40, 66, "Profile results", 20, TEXT, 750, SANS),
        t(1160, 64, "LIVE GITHUB DATA  ·  WEEKLY REFRESH", 11.5, MUTED, 700, MONO, anchor="end", spacing=1.4),
        f'<line x1="40" y1="84" x2="1160" y2="84" stroke="{LINE}" stroke-width="1.2"/>',
    ]

    # ---- stat readouts (Monkeytype results style) ----
    # The headline value carries the Trance pink<->blue cycle (like result values).
    parts.append(
        f'<text class="trance" x="40" y="158" font-family="{MONO}" font-size="76" '
        f'font-weight="800" fill="{ACCENT}">{ORIGINAL_PROJECTS}</text>'
    )
    parts.append(t(44, 186, "PROJECTS SHIPPED", 12.5, MUTED, 700, MONO, spacing=1.6))
    parts.append(f'<line x1="212" y1="112" x2="212" y2="192" stroke="{LINE}" stroke-width="1.2"/>')

    secondary = [
        (244, str(LIVE_DEMOS), "live demos"),
        (474, str(UNIT_TESTS), "unit tests"),
        (704, str(repo_count), "repositories"),
        (934, "0", "api keys"),
    ]
    for x, value, label in secondary:
        parts.append(t(x, 146, value, 34, TEXT, 700, MONO))
        parts.append(t(x + 2, 172, label, 11.5, FAINT, 600, MONO))

    parts.append(f'<line x1="40" y1="210" x2="1160" y2="210" stroke="{LINE}" stroke-width="1.2"/>')

    # ---- primary-language horizontal bars ----
    parts.append(t(40, 244, "Projects by primary language", 15.5, TEXT, 700, SANS))
    parts.append(t(1160, 244, "REPO COUNT", 11, FAINT, 700, MONO, anchor="end", spacing=1.4))

    ordered = sorted(primary.items(), key=lambda kv: kv[1], reverse=True)
    max_count = max(primary.values()) if primary else 1
    x0, plot_w = 210, 600
    top, pitch, bar_h = 268, 52, 22

    # grid lines + ticks (0,2,4,6,8)
    for v in (0, 2, 4, 6, 8):
        gx = x0 + (v / 9.0) * plot_w
        parts.append(f'<line x1="{gx:.1f}" y1="262" x2="{gx:.1f}" y2="452" stroke="{GRID}" stroke-width="1"/>')
        parts.append(t(gx, 470, str(v), 10.5, FAINT, 600, MONO, anchor="middle"))

    for i, (lang, count) in enumerate(ordered):
        by = top + i * pitch
        color = LANG_COLORS.get(lang, LANG_COLORS["Other"])
        w = max(14, (count / 9.0) * plot_w)
        parts.append(t(40, by + 16, lang, 13, TEXT2, 600, MONO))
        parts.append(
            f'<rect x="{x0}" y="{by}" width="{w:.1f}" height="{bar_h}" rx="6" fill="{color}"/>'
        )
        parts.append(t(x0 + w + 12, by + 16, str(count), 14, TEXT, 800, MONO))

    parts.append(f'<line x1="40" y1="492" x2="1160" y2="492" stroke="{LINE}" stroke-width="1.2"/>')

    # ---- byte composition stacked bar ----
    total_bytes = sum(bytes_map.values()) or 1
    ordered_bytes = sorted(bytes_map.items(), key=lambda kv: kv[1], reverse=True)

    parts.append(t(40, 528, "Code composition by bytes", 15.5, TEXT, 700, SANS))
    parts.append(t(1160, 528, f"{total_bytes / 1_000_000:.2f} MB TOTAL", 11, FAINT, 700, MONO, anchor="end", spacing=1.2))

    bx, by, bw, bh = 40, 544, 1120, 16
    parts.append(f'<clipPath id="stackClip"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8"/></clipPath>')
    parts.append(f'<g clip-path="url(#stackClip)">')
    cursor = bx
    for lang, size in ordered_bytes:
        seg = (size / total_bytes) * bw
        color = LANG_COLORS.get(lang, LANG_COLORS["Other"])
        parts.append(f'<rect x="{cursor:.2f}" y="{by}" width="{seg + 0.6:.2f}" height="{bh}" fill="{color}"/>')
        cursor += seg
    parts.append('</g>')

    # legend: 3 columns x 2 rows
    col_x = [40, 420, 800]
    row_y = [592, 622]
    for i, (lang, size) in enumerate(ordered_bytes):
        cx = col_x[i % 3]
        cy = row_y[i // 3]
        pct = size / total_bytes * 100
        color = LANG_COLORS.get(lang, LANG_COLORS["Other"])
        parts.append(f'<rect x="{cx}" y="{cy - 11}" width="12" height="12" rx="3" fill="{color}"/>')
        parts.append(t(cx + 20, cy, lang, 12.5, TEXT2, 600, MONO))
        parts.append(t(cx + 340, cy, f"{pct:.1f}%", 12.5, MUTED, 700, MONO, anchor="end"))

    parts.append("</svg>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Section icons (dark tile + muted chart glyphs)
# ---------------------------------------------------------------------------


def icon_ai() -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" role="img" aria-label="AI and agents">
  <rect width="32" height="32" rx="8" fill="{SURFACE}" stroke="{LINE}" stroke-width="1.4"/>
  <g stroke="{ACCENT}" stroke-width="1.7" stroke-linecap="round">
    <line x1="10.5" y1="10.5" x2="21.5" y2="9"/>
    <line x1="10.5" y1="10.5" x2="16" y2="22"/>
    <line x1="21.5" y1="9" x2="16" y2="22"/>
  </g>
  <g fill="{ACCENT}">
    <circle cx="10.5" cy="10.5" r="2.7"/>
    <circle cx="21.5" cy="9" r="2.7"/>
    <circle cx="16" cy="22" r="2.7"/>
  </g>
</svg>
'''


def icon_tools() -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" role="img" aria-label="Developer tools">
  <rect width="32" height="32" rx="8" fill="{SURFACE}" stroke="{LINE}" stroke-width="1.4"/>
  <path d="M16 6.4 L23.6 9.3 V15.3 C23.6 19.9 20.5 23 16 24.7 C11.5 23 8.4 19.9 8.4 15.3 V9.3 Z"
        fill="none" stroke="#4d9bff" stroke-width="2" stroke-linejoin="round"/>
  <path d="M12.6 15.7 L15 18.1 L19.6 13" fill="none" stroke="#4d9bff"
        stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''


def icon_web() -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" role="img" aria-label="Web apps">
  <rect width="32" height="32" rx="8" fill="{SURFACE}" stroke="{LINE}" stroke-width="1.4"/>
  <rect x="6.6" y="8.2" width="18.8" height="15.8" rx="2.6" fill="none" stroke="#02d3b0" stroke-width="2"/>
  <line x1="6.6" y1="13" x2="25.4" y2="13" stroke="#02d3b0" stroke-width="2"/>
  <circle cx="9.7" cy="10.6" r="1.1" fill="#02d3b0"/>
  <circle cx="13" cy="10.6" r="1.1" fill="#02d3b0"/>
  <line x1="10" y1="17.2" x2="22" y2="17.2" stroke="#02d3b0" stroke-width="1.8" stroke-linecap="round" opacity="0.9"/>
  <line x1="10" y1="20.3" x2="18" y2="20.3" stroke="#02d3b0" stroke-width="1.8" stroke-linecap="round" opacity="0.9"/>
</svg>
'''


def main() -> int:
    data = collect_data()
    ASSETS.mkdir(parents=True, exist_ok=True)
    outputs = {
        "banner.svg": banner_svg(),
        "stats.svg": stats_svg(data),
        "icon-ai.svg": icon_ai(),
        "icon-tools.svg": icon_tools(),
        "icon-web.svg": icon_web(),
    }
    for name, content in outputs.items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote assets/{name} ({len(content)} bytes)")
    print("data:", json.dumps(
        {"repos": data["repo_count"], "primary": data["primary"],
         "bytes_total": sum(data["bytes"].values())}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
