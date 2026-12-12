#!/usr/bin/env python3
"""Generate dark & light cinema-style animated SVGs for RajJasani's GitHub profile.

Pure Python standard library (zero external dependencies).
Supports switching accent themes via --theme (amber, cobalt, emerald, crimson)
and fetches live GitHub stats & 365-day contributions (with cached snapshot fallback).
"""

from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

USERNAME = "RajJasani"
REPO_ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = REPO_ROOT / "assets"
LINKS_DIR = ASSETS_DIR / "links"
DATA_CACHE_PATH = ASSETS_DIR / "profile-telemetry.json"

THEMES = {
    "amber": {
        "label": "amber",
        "dark": {
            "accent": "#F59E0B",
            "accent2": "#FB923C",
            "flare": "#FDE68A",
            "lock": "#34D399",
        },
        "light": {
            "accent": "#D97706",
            "accent2": "#EA580C",
            "flare": "#F59E0B",
            "lock": "#059669",
        },
    },
    "cobalt": {
        "label": "cobalt",
        "dark": {
            "accent": "#38BDF8",
            "accent2": "#818CF8",
            "flare": "#BAE6FD",
            "lock": "#34D399",
        },
        "light": {
            "accent": "#0284C7",
            "accent2": "#4F46E5",
            "flare": "#38BDF8",
            "lock": "#059669",
        },
    },
    "emerald": {
        "label": "emerald",
        "dark": {
            "accent": "#10B981",
            "accent2": "#34D399",
            "flare": "#A7F3D0",
            "lock": "#38BDF8",
        },
        "light": {
            "accent": "#059669",
            "accent2": "#0D9488",
            "flare": "#10B981",
            "lock": "#0284C7",
        },
    },
    "crimson": {
        "label": "crimson",
        "dark": {
            "accent": "#F43F5E",
            "accent2": "#FB7185",
            "flare": "#FECDD3",
            "lock": "#34D399",
        },
        "light": {
            "accent": "#E11D48",
            "accent2": "#DB2777",
            "flare": "#FB7185",
            "lock": "#059669",
        },
    },
}

MODES = {
    "dark": {
        "bg": "#0A0C10",
        "letterbox": "#050608",
        "sprocket": "#161B24",
        "surface": "#121620",
        "surface2": "#1A202E",
        "border": "#262E3F",
        "text": "#F4F4F5",
        "muted": "#8B949E",
        "note_bg": "#FEF08A",
        "note_text": "#1F2937",
        "pill_bg": "#151923",
        "pill_border": "#2D3546",
        "grid_line": "#1D2433",
    },
    "light": {
        "bg": "#F6F4EE",
        "letterbox": "#16161A",
        "sprocket": "#2C2C34",
        "surface": "#FFFFFF",
        "surface2": "#ECE9DF",
        "border": "#D8D4C7",
        "text": "#141418",
        "muted": "#5C5A54",
        "note_bg": "#FEF08A",
        "note_text": "#1C1917",
        "pill_bg": "#FFFFFF",
        "pill_border": "#D5D1C5",
        "grid_line": "#E4E0D4",
    },
}


def http_get(url: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8")


def fetch_live_telemetry() -> dict:
    user = json.loads(http_get(f"https://api.github.com/users/{USERNAME}"))
    repos = json.loads(http_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100"))

    lang_totals: dict[str, int] = {}
    stars = 0
    for r in repos:
        stars += int(r.get("stargazers_count", 0))
        if r.get("fork"):
            continue
        langs = json.loads(http_get(r["languages_url"]))
        for k, v in langs.items():
            lang_totals[k] = lang_totals.get(k, 0) + int(v)

    contrib_html = http_get(f"https://github.com/users/{USERNAME}/contributions")
    cells = dict(
        re.findall(
            r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[^"]+)"',
            contrib_html,
        )
    )
    if not cells:
        cells = {
            dt: cid
            for cid, dt in re.findall(
                r'id="(contribution-day-component-[^"]+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"',
                contrib_html,
            )
        }

    tips = dict(
        re.findall(
            r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>',
            contrib_html,
        )
    )

    daily = []
    for dt, cid in sorted(cells.items()):
        txt = tips.get(cid, "")
        m = re.match(r"(\d+)\s+contribution", txt)
        cnt = int(m.group(1)) if m else 0
        daily.append({"date": dt, "count": cnt})

    daily = daily[-365:]
    return {
        "username": USERNAME,
        "public_repos": int(user.get("public_repos", len(repos))),
        "followers": int(user.get("followers", 0)),
        "stars": stars,
        "created_year": int(user.get("created_at", "2026")[:4]),
        "languages": lang_totals,
        "daily": daily,
        "synced_at": datetime.utcnow().strftime("%Y-%m-%d"),
    }


def load_telemetry(offline: bool = False) -> dict:
    if not offline:
        try:
            data = fetch_live_telemetry()
            DATA_CACHE_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return data
        except Exception as exc:
            print(f"[warn] Live GitHub fetch skipped ({exc}); using cached telemetry.")
    if DATA_CACHE_PATH.exists():
        return json.loads(DATA_CACHE_PATH.read_text(encoding="utf-8"))
    raise RuntimeError("No telemetry data available and live fetch failed.")


def analyze_telemetry(data: dict) -> dict:
    daily = data["daily"]
    total = sum(d["count"] for d in daily)
    active_days = sum(1 for d in daily if d["count"] > 0)
    peak_day = max(daily, key=lambda d: d["count"]) if daily else {"date": "2026-01-01", "count": 0}

    longest = 0
    cur = 0
    for d in daily:
        if d["count"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0

    bursts = []
    in_burst = False
    b_start = 0
    b_sum = 0
    for idx, d in enumerate(daily):
        if d["count"] > 0:
            if not in_burst:
                in_burst = True
                b_start = idx
                b_sum = d["count"]
            else:
                b_sum += d["count"]
        else:
            if in_burst:
                length = idx - b_start
                if length >= 2 and b_sum >= 15:
                    bursts.append(
                        {
                            "start_idx": b_start,
                            "end_idx": idx - 1,
                            "days": length,
                            "count": b_sum,
                            "start_date": daily[b_start]["date"],
                            "end_date": daily[idx - 1]["date"],
                        }
                    )
                in_burst = False
    if in_burst:
        length = len(daily) - b_start
        if length >= 2 and b_sum >= 15:
            bursts.append(
                {
                    "start_idx": b_start,
                    "end_idx": len(daily) - 1,
                    "days": length,
                    "count": b_sum,
                    "start_date": daily[b_start]["date"],
                    "end_date": daily[-1]["date"],
                }
            )

    biggest_burst = max(bursts, key=lambda b: b["count"]) if bursts else None

    wd_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wd_counts = [0] * 7
    for d in daily:
        wd = datetime.strptime(d["date"], "%Y-%m-%d").weekday()
        wd_counts[wd] += d["count"]

    monthly_map: dict[str, int] = {}
    for d in daily:
        ym = d["date"][:7]
        monthly_map[ym] = monthly_map.get(ym, 0) + d["count"]
    monthly = sorted(monthly_map.items())[-12:]

    raw_langs = data.get("languages", {})
    total_bytes = sum(raw_langs.values()) or 1
    sorted_langs = sorted(raw_langs.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = []
    other_bytes = 0
    for idx, (name, b) in enumerate(sorted_langs):
        if idx < 4:
            top_langs.append((name, b, round(b * 100 / total_bytes, 1)))
        else:
            other_bytes += b
    if other_bytes > 0:
        top_langs.append(("Other", other_bytes, round(other_bytes * 100 / total_bytes, 1)))

    return {
        "total": total,
        "active_days": active_days,
        "peak_day": peak_day,
        "longest_streak": longest,
        "bursts": bursts,
        "biggest_burst": biggest_burst,
        "weekdays": list(zip(wd_names, wd_counts)),
        "monthly": monthly,
        "top_langs": top_langs,
        "public_repos": data["public_repos"],
        "followers": data["followers"],
        "stars": data["stars"],
        "created_year": data["created_year"],
        "daily": daily,
        "synced_at": data["synced_at"],
    }


def build_hero_svg(mode: str, theme_name: str, stats: dict) -> str:
    """35mm anamorphic cinema title card (no photo, pure movie opening sequence)."""
    m = MODES[mode]
    t = THEMES[theme_name][mode]
    accent = t["accent"]
    accent2 = t["accent2"]
    flare = t["flare"]
    lock_col = t["lock"]

    # Monthly bokeh circles behind the cinema frame
    monthly = stats["monthly"]
    max_m = max((v for _, v in monthly), default=1) or 1
    bokeh_coords = [
        (135, 145), (275, 425), (410, 120), (520, 445),
        (650, 140), (770, 420), (890, 130), (1010, 405),
        (1075, 175), (210, 290), (860, 275), (975, 310),
    ]
    bokeh_svg = []
    for i, ((_, val), (bx, by)) in enumerate(zip(monthly, bokeh_coords)):
        ratio = val / max_m
        rad = round(16 + ratio * 44, 1)
        op = round(0.05 + ratio * 0.20, 3)
        col = accent if i % 2 == 0 else accent2
        bokeh_svg.append(
            f'<circle cx="{bx}" cy="{by}" r="{rad}" fill="{col}" fill-opacity="{op}" class="dr" style="animation-duration:{7 + (i % 5)}s"/>'
        )
    bokeh_str = "\n      ".join(bokeh_svg)

    # 35mm film sprocket holes along top (y=12) and bottom (y=536) letterbox bars
    sprockets = []
    for sx in range(28, 1172, 38):
        sprockets.append(f'<rect x="{sx}" y="11" width="16" height="10" rx="2.5" fill="{m["sprocket"]}" />')
        sprockets.append(f'<rect x="{sx}" y="539" width="16" height="10" rx="2.5" fill="{m["sprocket"]}" />')
    sprocket_str = "\n      ".join(sprockets)

    burst_txt = (
        f"REEL PEAK: {stats['biggest_burst']['days']}d · {stats['biggest_burst']['count']} commits"
        if stats["biggest_burst"]
        else f"{stats['total']} commits / yr"
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="560" viewBox="0 0 1200 560" fill="none" role="img" aria-label="Raj Jasani — Cinema Opening Title Card. A 35mm anamorphic viewfinder hunts through scene notes and production tabs, then locks focus onto the title card.">
  <defs>
    <clipPath id="cinemaClip">
      <rect x="6" y="6" width="1188" height="548" rx="16" />
    </clipPath>
    <radialGradient id="vignette" cx="50%" cy="50%" r="68%">
      <stop offset="55%" stop-color="{m['bg']}" stop-opacity="0" />
      <stop offset="100%" stop-color="#000000" stop-opacity="{'0.58' if mode == 'dark' else '0.09'}" />
    </radialGradient>
    <linearGradient id="anamorphicFlare" x1="0%" y1="50%" x2="100%" y2="50%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0" />
      <stop offset="30%" stop-color="{accent}" stop-opacity="0.22" />
      <stop offset="50%" stop-color="{flare}" stop-opacity="0.72" />
      <stop offset="70%" stop-color="{accent2}" stop-opacity="0.22" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="scanSweep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0" />
      <stop offset="50%" stop-color="{flare}" stop-opacity="0.32" />
      <stop offset="100%" stop-color="{lock_col}" stop-opacity="0" />
    </linearGradient>
    <pattern id="filmGrain" x="0" y="0" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="3" cy="5" r="0.8" fill="{m['muted']}" fill-opacity="0.14" />
      <circle cx="15" cy="17" r="0.7" fill="{m['muted']}" fill-opacity="0.10" />
    </pattern>
  </defs>

  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, monospace; }}
    .dr {{ animation: drift 8s ease-in-out infinite; }}
    .rec {{ animation: blink 1.2s steps(1) infinite; }}
    .huntScene {{ animation: sceneFade 2.4s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .reticleMove {{ animation: reticleHunt 2.35s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    .reticleCol {{ animation: lockTint 2.4s step-end forwards; }}
    .titleLock {{ animation: titleReveal 0.9s cubic-bezier(0.16, 1, 0.3, 1) 2.1s both; }}
    .creditsIn {{ animation: slideUp 0.65s cubic-bezier(0.16, 1, 0.3, 1) 2.45s both; }}
    .flareStreak {{ animation: flarePulse 1.5s cubic-bezier(0.16, 1, 0.3, 1) 2.2s both; }}
    .afHunt {{ animation: hideAtLock 2.35s step-end forwards; }}
    .afLock {{ animation: showAtLock 2.35s step-end forwards; }}
    .sweepLine {{ animation: sweepX 2.25s cubic-bezier(0.4, 0, 0.2, 1) 0.15s both; }}

    @keyframes drift {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(6px, -5px); }} }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.15; }} }}
    @keyframes sceneFade {{
      0% {{ opacity: 0.96; transform: scale(1); }}
      78% {{ opacity: 0.92; transform: scale(0.99); }}
      100% {{ opacity: 0.20; transform: scale(0.96); }}
    }}
    @keyframes reticleHunt {{
      0% {{ transform: translate(115px, 118px) scale(0.75); }}
      34% {{ transform: translate(780px, 112px) scale(0.84); }}
      66% {{ transform: translate(230px, 340px) scale(0.78); }}
      100% {{ transform: translate(516px, 228px) scale(1); }}
    }}
    @keyframes lockTint {{ 0% {{ stroke: {accent}; }} 100% {{ stroke: {lock_col}; }} }}
    @keyframes titleReveal {{
      0% {{ opacity: 0; transform: scale(1.06); }}
      100% {{ opacity: 1; transform: scale(1); }}
    }}
    @keyframes slideUp {{
      0% {{ opacity: 0; transform: translateY(10px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes flarePulse {{
      0% {{ opacity: 0; transform: scaleX(0.2); }}
      40% {{ opacity: 0.95; transform: scaleX(1.05); }}
      100% {{ opacity: 0.55; transform: scaleX(1); }}
    }}
    @keyframes hideAtLock {{ 0% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @keyframes showAtLock {{ 0% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
    @keyframes sweepX {{
      0% {{ transform: translateX(-180px); opacity: 0; }}
      15% {{ opacity: 0.85; }}
      85% {{ opacity: 0.85; }}
      100% {{ transform: translateX(1260px); opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .dr, .rec, .huntScene, .reticleMove, .reticleCol, .titleLock, .creditsIn, .flareStreak, .afHunt, .afLock, .sweepLine {{
        animation: none !important;
      }}
      .huntScene {{ opacity: 0.20; }}
      .reticleMove {{ transform: translate(516px, 228px); }}
      .reticleCol {{ stroke: {lock_col}; }}
      .titleLock, .creditsIn, .afLock {{ opacity: 1; }}
      .flareStreak {{ opacity: 0.55; }}
      .afHunt, .sweepLine {{ opacity: 0; }}
    }}
  </style>

  <g clip-path="url(#cinemaClip)">
    <!-- Cinema Canvas -->
    <rect x="6" y="6" width="1188" height="548" fill="{m['bg']}" />
    <rect x="6" y="6" width="1188" height="548" fill="url(#filmGrain)" />

    <!-- Monthly Commit Bokeh -->
    <g>
      {bokeh_str}
    </g>

    <!-- Pre-Title Floating Scene Props (Recede on Lock-On) -->
    <g class="huntScene">
      <g transform="translate(92, 108) rotate(-2)">
        <rect x="0" y="0" width="256" height="72" rx="8" fill="{m['surface']}" stroke="{m['border']}" stroke-width="1.2" />
        <circle cx="18" cy="22" r="4.5" fill="{accent}" />
        <text x="32" y="26" class="mono" fill="{m['text']}" font-size="13" font-weight="700">SCRIPT // ZeroPlate_ai</text>
        <text x="18" y="50" class="mono" fill="{m['muted']}" font-size="11">TypeScript · surplus routing</text>
      </g>

      <g transform="translate(836, 102) rotate(1.8)">
        <rect x="0" y="0" width="270" height="66" rx="8" fill="{m['surface']}" stroke="{m['border']}" stroke-width="1.2" />
        <text x="18" y="27" class="mono" fill="{lock_col}" font-size="11.5" font-weight="700">● {html.escape(burst_txt)}</text>
        <text x="18" y="48" class="mono" fill="{m['muted']}" font-size="11">{stats['total']} takes · {stats['public_repos']} reels</text>
      </g>

      <g transform="translate(152, 352) rotate(-2.5)">
        <rect x="0" y="0" width="246" height="98" rx="4" fill="{m['note_bg']}" />
        <rect x="0" y="0" width="246" height="17" fill="#EAB308" fill-opacity="0.45" />
        <text x="16" y="42" class="sans" fill="{m['note_text']}" font-size="13.5" font-weight="600">cut the noise, keep the</text>
        <text x="16" y="61" class="sans" fill="{m['note_text']}" font-size="13.5" font-weight="600">scenes that ship.</text>
        <text x="16" y="84" class="mono" fill="#713F12" font-size="10.5">— director's note, 02:14am</text>
      </g>
    </g>

    <!-- Viewfinder Rule-of-Thirds & Crop Marks -->
    <g stroke="{m['muted']}" stroke-opacity="0.22" stroke-width="1">
      <line x1="400" y1="68" x2="400" y2="492" stroke-dasharray="3 6" />
      <line x1="800" y1="68" x2="800" y2="492" stroke-dasharray="3 6" />
      <line x1="40" y1="205" x2="1160" y2="205" stroke-dasharray="3 6" />
      <line x1="40" y1="355" x2="1160" y2="355" stroke-dasharray="3 6" />
    </g>
    <path d="M36 96 L36 74 L58 74" stroke="{m['muted']}" stroke-opacity="0.55" stroke-width="1.8" />
    <path d="M1142 74 L1164 74 L1164 96" stroke="{m['muted']}" stroke-opacity="0.55" stroke-width="1.8" />
    <path d="M36 464 L36 486 L58 486" stroke="{m['muted']}" stroke-opacity="0.55" stroke-width="1.8" />
    <path d="M1142 486 L1164 486 L1164 464" stroke="{m['muted']}" stroke-opacity="0.55" stroke-width="1.8" />

    <!-- Hunting Autofocus Bracket -->
    <g class="reticleMove">
      <g transform="translate(-84, -52)">
        <path class="reticleCol" d="M0 24 L0 0 L24 0" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" />
        <path class="reticleCol" d="M144 0 L168 0 L168 24" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" />
        <path class="reticleCol" d="M0 80 L0 104 L24 104" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" />
        <path class="reticleCol" d="M144 104 L168 104 L168 80" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" />
      </g>
    </g>

    <!-- Anamorphic Horizontal Lens Flare -->
    <rect class="flareStreak" style="transform-origin:600px 282px" x="120" y="280" width="960" height="3.5" rx="2" fill="url(#anamorphicFlare)" />

    <!-- Locked Movie Title Card (NO PHOTO — Pure Cinema Typography) -->
    <g class="titleLock">
      <text x="600" y="182" text-anchor="middle" class="mono" fill="{accent}" font-size="12.5" font-weight="700" letter-spacing="4.2">A CODE &amp; SYSTEMS PRODUCTION  ·  INDIA</text>
      <text x="600" y="274" text-anchor="middle" class="sans" fill="{m['text']}" font-size="84" font-weight="800" letter-spacing="-2.4">RAJ JASANI</text>

      <g class="creditsIn">
        <text x="600" y="330" text-anchor="middle" class="sans" fill="{m['muted']}" font-size="20" font-weight="500" letter-spacing="0.4">
          Systems, Applied AI &amp; Full-Stack <tspan fill="{accent}">·</tspan> directed in quiet terminals
        </text>

        <!-- Bottom Billing / Credits Strip -->
        <text x="600" y="384" text-anchor="middle" class="mono" fill="{m['muted']}" font-size="11.5" letter-spacing="1.6">
          <tspan fill="{m['muted']}">FEATURING</tspan>  <tspan fill="{m['text']}" font-weight="700">ZEROPLATE.AI</tspan>  <tspan fill="{accent}">/</tspan>  <tspan fill="{m['text']}" font-weight="700">POTIONPULSE</tspan>  <tspan fill="{accent}">/</tspan>  <tspan fill="{m['text']}" font-weight="700">REPOQUEST</tspan>  <tspan fill="{accent}">/</tspan>  <tspan fill="{m['text']}" font-weight="700">JASANI.DEV</tspan>
        </text>
      </g>
    </g>

    <!-- Optical Sweep -->
    <rect class="sweepLine" x="0" y="60" width="160" height="440" fill="url(#scanSweep)" />

    <!-- Subtle Vignette -->
    <rect x="6" y="6" width="1188" height="548" fill="url(#vignette)" pointer-events="none" />

    <!-- 35mm Letterbox Bars & Sprocket Film Rails -->
    <rect x="6" y="6" width="1188" height="54" fill="{m['letterbox']}" />
    <rect x="6" y="500" width="1188" height="54" fill="{m['letterbox']}" />
    <g>
      {sprocket_str}
    </g>

    <!-- Top Letterbox Cinema HUD -->
    <circle cx="42" cy="41" r="4.5" fill="#EF4444" class="rec" />
    <text x="55" y="45" class="mono" fill="#F4F4F5" font-size="11" font-weight="700" letter-spacing="1.2">REC</text>
    <text x="98" y="45" class="mono" fill="#9CA3AF" font-size="10.5" letter-spacing="0.8">REEL 01 · 35MM ANAMORPHIC · 2.39:1 · 24FPS</text>

    <g class="afHunt">
      <text x="1162" y="45" text-anchor="end" class="mono" fill="{accent}" font-size="11" font-weight="700" letter-spacing="1">AF-C // HUNTING FOCUS</text>
    </g>
    <g class="afLock">
      <text x="1162" y="45" text-anchor="end" class="mono" fill="{lock_col}" font-size="11" font-weight="700" letter-spacing="1">SCENE LOCKED ✓</text>
    </g>

    <!-- Bottom Letterbox Cinema HUD -->
    <text x="36" y="523" class="mono" fill="#9CA3AF" font-size="10.5" letter-spacing="1">TC 00:00:02:14  //  @RAJJASANI  //  {stats['total']} TAKES</text>
    <text x="1162" y="523" text-anchor="end" class="mono" fill="#9CA3AF" font-size="10.5" letter-spacing="1">GRADE: {theme_name.upper()} · {mode.upper()}</text>
  </g>

  <rect x="6" y="6" width="1188" height="548" rx="16" stroke="{m['border']}" stroke-width="1.5" />
</svg>'''
    ET.fromstring(svg)
    return svg


def build_signal_svg(mode: str, theme_name: str, stats: dict) -> str:
    """NLE Editing Suite / 365-day Signal Waveform & Telemetry Monitor."""
    m = MODES[mode]
    t = THEMES[theme_name][mode]
    accent = t["accent"]
    accent2 = t["accent2"]
    lock_col = t["lock"]

    daily = stats["daily"]
    n_days = max(len(daily), 1)
    max_c = max((d["count"] for d in daily), default=1) or 1

    plot_x = 44
    plot_w = 1112
    base_y = 284
    max_h = 152

    pts = []
    area_pts = [f"{plot_x},{base_y}"]
    for i, d in enumerate(daily):
        x = plot_x + (i / max(n_days - 1, 1)) * plot_w
        val = d["count"]
        h = (math.sqrt(val) / math.sqrt(max_c)) * max_h if val > 0 else 0
        y = base_y - h
        pts.append(f"{x:.1f},{y:.1f}")
        area_pts.append(f"{x:.1f},{y:.1f}")
    area_pts.append(f"{plot_x + plot_w:.1f},{base_y}")

    polyline_str = " ".join(pts)
    area_str = " ".join(area_pts)

    burst_bands = []
    for b in stats["bursts"]:
        x1 = plot_x + (b["start_idx"] / max(n_days - 1, 1)) * plot_w - 3
        x2 = plot_x + (b["end_idx"] / max(n_days - 1, 1)) * plot_w + 3
        bw = max(x2 - x1, 6)
        burst_bands.append(
            f'<rect x="{x1:.1f}" y="116" width="{bw:.1f}" height="172" rx="2" fill="{accent}" fill-opacity="0.13" />'
        )
        if stats["biggest_burst"] and b["start_idx"] == stats["biggest_burst"]["start_idx"]:
            burst_bands.append(
                f'<text x="{x1 + bw/2:.1f}" y="109" text-anchor="middle" class="mono" fill="{accent}" font-size="10" font-weight="700">ACT I ({b["days"]}d · {b["count"]})</text>'
            )
    burst_bands_str = "\n    ".join(burst_bands)

    last_x = plot_x + plot_w
    last_val = daily[-1]["count"] if daily else 0
    last_y = base_y - ((math.sqrt(last_val) / math.sqrt(max_c)) * max_h if last_val > 0 else 0)

    month_labels = []
    seen_months = set()
    for i, d in enumerate(daily):
        ym = d["date"][:7]
        if ym not in seen_months and (i == 0 or d["date"][8:10] <= "07"):
            seen_months.add(ym)
            mx = plot_x + (i / max(n_days - 1, 1)) * plot_w
            mon_name = datetime.strptime(d["date"], "%Y-%m-%d").strftime("%b")
            month_labels.append(
                f'<text x="{mx:.1f}" y="304" class="mono" fill="{m["muted"]}" font-size="10">{mon_name}</text>'
            )
    month_labels_str = "\n    ".join(month_labels)

    max_wd = max((v for _, v in stats["weekdays"]), default=1) or 1
    wd_bars = []
    busiest_wd = max(stats["weekdays"], key=lambda x: x[1])[0]
    for idx, (day_lbl, cnt) in enumerate(stats["weekdays"]):
        bx = 442 + idx * 44
        bh = max(4, (cnt / max_wd) * 98) if cnt > 0 else 4
        by = 482 - bh
        is_peak = day_lbl == busiest_wd
        fill_c = accent if is_peak else accent2
        op = "0.95" if is_peak else "0.45"
        wd_bars.append(
            f'<rect x="{bx}" y="{by:.1f}" width="26" height="{bh:.1f}" rx="4" fill="{fill_c}" fill-opacity="{op}" />'
        )
        wd_bars.append(
            f'<text x="{bx + 13}" y="{by - 6:.1f}" text-anchor="middle" class="mono" fill="{m["text"] if is_peak else m["muted"]}" font-size="10" font-weight="{"700" if is_peak else "500"}">{cnt}</text>'
        )
        wd_bars.append(
            f'<text x="{bx + 13}" y="502" text-anchor="middle" class="mono" fill="{m["text"] if is_peak else m["muted"]}" font-size="10.5" font-weight="{"700" if is_peak else "500"}">{day_lbl}</text>'
        )
    wd_bars_str = "\n    ".join(wd_bars)

    lang_colors = {
        "TypeScript": "#3178C6",
        "Python": "#3776AB",
        "JavaScript": "#F7DF1E",
        "HTML": "#E34F26",
        "CSS": "#1572B6",
        "C++": "#00599C",
        "Other": "#64748B",
    }
    bar_x = 804
    total_bar_w = 332
    lang_rects = []
    lang_legend = []
    cur_bx = bar_x
    for idx, (lname, _, pct) in enumerate(stats["top_langs"]):
        seg_w = max(4.0, (pct / 100.0) * total_bar_w)
        if idx == len(stats["top_langs"]) - 1:
            seg_w = max(3.0, (bar_x + total_bar_w) - cur_bx)
        lcol = lang_colors.get(lname, accent)
        lang_rects.append(
            f'<rect x="{cur_bx:.1f}" y="400" width="{seg_w:.1f}" height="12" rx="2" fill="{lcol}" />'
        )
        cur_bx += seg_w

        ly = 438 + idx * 21
        lang_legend.append(
            f'<circle cx="810" cy="{ly - 3.5}" r="4.5" fill="{lcol}" />'
            f'<text x="822" y="{ly}" class="mono" fill="{m["text"]}" font-size="11.5" font-weight="600">{html.escape(lname)}</text>'
            f'<text x="1136" y="{ly}" text-anchor="end" class="mono" fill="{m["muted"]}" font-size="11.5">{pct:.1f}%</text>'
        )
    lang_rects_str = "\n    ".join(lang_rects)
    lang_legend_str = "\n    ".join(lang_legend)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="580" viewBox="0 0 1200 580" fill="none" role="img" aria-label="Signal telemetry timeline for RajJasani: {stats['total']} contributions over {stats['active_days']} active days, longest streak {stats['longest_streak']} days.">
  <defs>
    <clipPath id="winClip">
      <rect x="6" y="6" width="1188" height="568" rx="16" />
    </clipPath>
    <linearGradient id="areaGrad" x1="0" y1="120" x2="0" y2="290" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.32" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.01" />
    </linearGradient>
  </defs>

  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, monospace; }}
    .waveDraw {{
      stroke-dasharray: 2600;
      stroke-dashoffset: 2600;
      animation: drawWave 2.2s cubic-bezier(0.22, 1, 0.36, 1) 0.2s forwards;
    }}
    .livePulse {{ animation: pulse 2s ease-in-out infinite; }}
    @keyframes drawWave {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes pulse {{ 0%, 100% {{ r: 4; opacity: 1; }} 50% {{ r: 7; opacity: 0.35; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .waveDraw {{ stroke-dashoffset: 0; animation: none !important; }}
      .livePulse {{ animation: none !important; }}
    }}
  </style>

  <g clip-path="url(#winClip)">
    <rect x="6" y="6" width="1188" height="568" fill="{m['bg']}" />

    <!-- Editing Suite Header Bar -->
    <rect x="6" y="6" width="1188" height="46" fill="{m['surface']}" />
    <line x1="6" y1="52" x2="1194" y2="52" stroke="{m['border']}" stroke-width="1" />
    <circle cx="30" cy="29" r="5.5" fill="#FF5F57" />
    <circle cx="50" cy="29" r="5.5" fill="#FEBC2E" />
    <circle cx="70" cy="29" r="5.5" fill="#28C840" />

    <path d="M96 52 Q104 52 104 44 V22 Q104 14 112 14 H338 Q346 14 346 22 V44 Q346 52 354 52 Z" fill="{m['bg']}" />
    <circle cx="124" cy="33" r="4" fill="{lock_col}" />
    <text x="136" y="37" class="mono" fill="{m['text']}" font-size="11.5" font-weight="600">signal.mov — RajJasani</text>

    <rect x="930" y="18" width="240" height="24" rx="12" fill="{m['surface2']}" stroke="{m['border']}" stroke-width="1" />
    <text x="1050" y="34" text-anchor="middle" class="mono" fill="{m['muted']}" font-size="10.5">synced {stats['synced_at']} · {theme_name}/{mode}</text>

    <!-- Seismograph Header -->
    <text x="44" y="88" class="mono" fill="{accent}" font-size="11" font-weight="700" letter-spacing="1.2">TIMELINE // 365-DAY AUDIO-COMMIT WAVEFORM</text>
    <text x="1156" y="88" text-anchor="end" class="mono" fill="{m['muted']}" font-size="11">peak take: {stats['peak_day']['count']} commits ({stats['peak_day']['date']})</text>

    <line x1="44" y1="132" x2="1156" y2="132" stroke="{m['grid_line']}" stroke-width="1" stroke-dasharray="3 4" />
    <line x1="44" y1="208" x2="1156" y2="208" stroke="{m['grid_line']}" stroke-width="1" stroke-dasharray="3 4" />
    <line x1="44" y1="284" x2="1156" y2="284" stroke="{m['border']}" stroke-width="1.2" />

    {burst_bands_str}

    <polygon points="{area_str}" fill="url(#areaGrad)" />
    <polyline points="{polyline_str}" fill="none" stroke="{accent}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" class="waveDraw" />

    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="5" fill="{lock_col}" fill-opacity="0.35" class="livePulse" />
    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.5" fill="{lock_col}" />

    {month_labels_str}

    <line x1="44" y1="326" x2="1156" y2="326" stroke="{m['border']}" stroke-width="1" />

    <!-- Card 1: Counters -->
    <rect x="44" y="346" width="352" height="198" rx="12" fill="{m['surface']}" stroke="{m['border']}" stroke-width="1.2" />
    <text x="66" y="374" class="mono" fill="{m['muted']}" font-size="11" font-weight="700" letter-spacing="1">PRODUCTION COUNTERS</text>

    <text x="66" y="418" class="sans" fill="{m['text']}" font-size="28" font-weight="800">{stats['total']}</text>
    <text x="66" y="435" class="mono" fill="{m['muted']}" font-size="10.5">takes (12m commits)</text>

    <text x="230" y="418" class="sans" fill="{accent}" font-size="28" font-weight="800">{stats['active_days']}</text>
    <text x="230" y="435" class="mono" fill="{m['muted']}" font-size="10.5">shoot days</text>

    <text x="66" y="488" class="sans" fill="{m['text']}" font-size="26" font-weight="800">{stats['longest_streak']}d</text>
    <text x="66" y="505" class="mono" fill="{m['muted']}" font-size="10.5">longest run</text>

    <text x="230" y="488" class="sans" fill="{m['text']}" font-size="26" font-weight="800">{stats['public_repos']}</text>
    <text x="230" y="505" class="mono" fill="{m['muted']}" font-size="10.5">public reels</text>

    <text x="66" y="530" class="mono" fill="{m['muted']}" font-size="10">followers: {stats['followers']} · debuted {stats['created_year']}</text>

    <!-- Card 2: Weekly Cadence -->
    <rect x="416" y="346" width="348" height="198" rx="12" fill="{m['surface']}" stroke="{m['border']}" stroke-width="1.2" />
    <text x="438" y="374" class="mono" fill="{m['muted']}" font-size="11" font-weight="700" letter-spacing="1">SHOOTING CADENCE</text>
    <text x="742" y="374" text-anchor="end" class="mono" fill="{accent}" font-size="10.5" font-weight="700">peak: {busiest_wd}</text>
    {wd_bars_str}
    <text x="438" y="530" class="mono" fill="{m['muted']}" font-size="10">commits by day of week (last 12 months)</text>

    <!-- Card 3: Language Share by Bytes -->
    <rect x="784" y="346" width="372" height="198" rx="12" fill="{m['surface']}" stroke="{m['border']}" stroke-width="1.2" />
    <text x="804" y="374" class="mono" fill="{m['muted']}" font-size="11" font-weight="700" letter-spacing="1">REEL FORMAT (BYTES)</text>
    <rect x="804" y="400" width="332" height="12" rx="4" fill="{m['surface2']}" />
    {lang_rects_str}
    {lang_legend_str}
  </g>

  <rect x="6" y="6" width="1188" height="568" rx="16" stroke="{m['border']}" stroke-width="1.4" />
</svg>'''
    ET.fromstring(svg)
    return svg


def build_end_svg(mode: str, theme_name: str, stats: dict) -> str:
    m = MODES[mode]
    t = THEMES[theme_name][mode]
    accent = t["accent"]
    lock_col = t["lock"]

    stripes = []
    for i in range(6):
        sx = 38 + i * 74
        stripes.append(
            f'<polygon points="{sx},0 {sx + 34},0 {sx + 16},24 {sx - 20},24" fill="{accent if i % 2 == 0 else m["text"]}" fill-opacity="0.85" />'
        )
    stripes_top = "\n      ".join(stripes)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="220" viewBox="0 0 1200 220" fill="none" role="img" aria-label="A cinema clapperboard snaps shut: that's a wrap. Raj Jasani.">
  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, monospace; }}
    .armSnap {{
      transform-origin: 356px 58px;
      animation: clapper 1.4s cubic-bezier(0.22, 1, 0.36, 1) 0.4s forwards;
    }}
    .boardShake {{
      transform-origin: 600px 120px;
      animation: shake 0.35s ease-out 1.48s both;
    }}
    @keyframes clapper {{
      0% {{ transform: rotate(-17deg); }}
      68% {{ transform: rotate(-17deg); }}
      82% {{ transform: rotate(1.5deg); }}
      100% {{ transform: rotate(0deg); }}
    }}
    @keyframes shake {{
      0%, 100% {{ transform: translateY(0); }}
      40% {{ transform: translateY(3px); }}
      75% {{ transform: translateY(-1px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .armSnap, .boardShake {{ animation: none !important; transform: none !important; }}
    }}
  </style>

  <g class="boardShake">
    <g class="armSnap" transform="translate(356, 32)">
      <rect x="0" y="0" width="488" height="24" rx="5" fill="{m['surface']}" stroke="{m['border']}" stroke-width="1.4" />
      {stripes_top}
      <circle cx="14" cy="12" r="3.5" fill="{m['muted']}" />
    </g>

    <g transform="translate(356, 60)">
      <rect x="0" y="0" width="488" height="136" rx="10" fill="{m['surface']}" stroke="{m['border']}" stroke-width="1.5" />
      <line x1="20" y1="36" x2="468" y2="36" stroke="{m['border']}" stroke-width="1" />
      <line x1="175" y1="0" x2="175" y2="36" stroke="{m['border']}" stroke-width="1" />
      <line x1="335" y1="0" x2="335" y2="36" stroke="{m['border']}" stroke-width="1" />

      <text x="20" y="23" class="mono" fill="{m['muted']}" font-size="11">SCENE <tspan fill="{m['text']}" font-weight="700">2026</tspan></text>
      <text x="192" y="23" class="mono" fill="{m['muted']}" font-size="11">TAKE <tspan fill="{accent}" font-weight="700">{stats['total']}</tspan></text>
      <text x="352" y="23" class="mono" fill="{m['muted']}" font-size="11">REEL <tspan fill="{lock_col}" font-weight="700">35MM</tspan></text>

      <text x="24" y="84" class="sans" fill="{m['text']}" font-size="32" font-weight="800" letter-spacing="-0.8">that's a wrap.</text>
      <text x="24" y="114" class="mono" fill="{m['muted']}" font-size="12">cut to black — back in the terminal.</text>
    </g>
  </g>
</svg>'''
    ET.fromstring(svg)
    return svg


def build_link_pill(label: str, icon_path: str, width: int, mode: str) -> str:
    m = MODES[mode]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="{html.escape(label)}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="27" rx="6" fill="{m['pill_bg']}" stroke="{m['pill_border']}" />
  <g transform="translate(10 7) scale(0.5833333333)">
    {icon_path.format(stroke=m['text'])}
  </g>
  <text x="30" y="18.3" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif" font-size="12.5" font-weight="600" fill="{m['text']}">{html.escape(label)}</text>
</svg>'''
    ET.fromstring(svg)
    return svg


def main() -> None:
    parser = argparse.ArgumentParser(description="Build movie-style dark/light profile SVGs for RajJasani.")
    parser.add_argument("--theme", choices=sorted(THEMES.keys()), default="amber", help="Accent palette theme")
    parser.add_argument("--offline", action="store_true", help="Use cached telemetry instead of live GitHub fetch")
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    LINKS_DIR.mkdir(parents=True, exist_ok=True)

    raw_data = load_telemetry(offline=args.offline)
    stats = analyze_telemetry(raw_data)

    for mode in ("dark", "light"):
        (ASSETS_DIR / f"cinema-hero-{mode}.svg").write_text(
            build_hero_svg(mode, args.theme, stats), encoding="utf-8"
        )
        (ASSETS_DIR / f"cinema-signal-{mode}.svg").write_text(
            build_signal_svg(mode, args.theme, stats), encoding="utf-8"
        )
        (ASSETS_DIR / f"cinema-end-{mode}.svg").write_text(
            build_end_svg(mode, args.theme, stats), encoding="utf-8"
        )

    links_spec = [
        (
            "linkedin",
            "LinkedIn",
            96,
            '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6zM2 9h4v12H2z" fill="none" stroke="{stroke}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/><circle cx="4" cy="4" r="2" fill="none" stroke="{stroke}" stroke-width="2.1"/>',
        ),
        (
            "github",
            "GitHub · @RajJasani",
            154,
            '<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22" fill="none" stroke="{stroke}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
        ),
        (
            "portfolio",
            "jasani.dev",
            104,
            '<circle cx="12" cy="12" r="10" fill="none" stroke="{stroke}" stroke-width="2.1"/><line x1="2" y1="12" x2="22" y2="12" stroke="{stroke}" stroke-width="2"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" fill="none" stroke="{stroke}" stroke-width="2"/>',
        ),
        (
            "repos",
            f"{stats['public_repos']} Repositories",
            136,
            '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" fill="none" stroke="{stroke}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
        ),
    ]

    for slug, label, width, icon in links_spec:
        for mode in ("dark", "light"):
            (LINKS_DIR / f"{slug}-{mode}.svg").write_text(
                build_link_pill(label, icon, width, mode), encoding="utf-8"
            )

    print(
        f"Built movie-style dark+light SVGs (theme={args.theme}): "
        f"{stats['total']} commits, {stats['active_days']} active days, "
        f"streak={stats['longest_streak']}d, repos={stats['public_repos']}"
    )


if __name__ == "__main__":
    main()
