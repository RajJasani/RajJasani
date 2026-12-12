#!/usr/bin/env python3
"""Generate self-hosted light & dark Risograph stats SVGs for RajJasani."""

from __future__ import annotations

import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

USERNAME = "RajJasani"
REPO_ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = REPO_ROOT / "assets"
CACHE_PATH = ASSETS_DIR / "profile-telemetry.json"

LANG_COLORS = {
    "TypeScript": "#3B5BFF",
    "Python": "#10B981",
    "JavaScript": "#F59E0B",
    "HTML": "#FF5A36",
    "Other": "#71717A",
}


def http_request(url: str, data: bytes | None = None, extra_headers: dict[str, str] | None = None) -> str:
    headers = {"User-Agent": "RajJasani-Profile-Sync"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def fetch_daily_via_graphql(token: str) -> list[dict]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    raw = http_request(
        "https://api.github.com/graphql",
        data=payload,
        extra_headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
    )
    parsed = json.loads(raw)
    if parsed.get("errors"):
        raise RuntimeError(f"GraphQL errors: {parsed['errors']}")
    weeks = parsed["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    daily = [
        {"date": day["date"], "count": int(day["contributionCount"])}
        for w in weeks
        for day in w["contributionDays"]
    ]
    return sorted(daily, key=lambda d: d["date"])[-365:]


def fetch_daily_via_html() -> list[dict]:
    contrib_html = http_request(f"https://github.com/users/{USERNAME}/contributions")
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
        m = re.match(r"(\d+)\s+contribution", tips.get(cid, ""))
        daily.append({"date": dt, "count": int(m.group(1)) if m else 0})
    return daily[-365:]


def fetch_all_repos() -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        batch = json.loads(
            http_request(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}")
        )
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_telemetry() -> dict:
    user = json.loads(http_request(f"https://api.github.com/users/{USERNAME}"))
    repos = fetch_all_repos()

    lang_totals: dict[str, int] = {}
    for r in repos:
        if r.get("fork"):
            continue
        langs = json.loads(http_request(r["languages_url"]))
        for k, v in langs.items():
            lang_totals[k] = lang_totals.get(k, 0) + int(v)

    token = os.environ.get("GITHUB_TOKEN")
    daily: list[dict] = []
    if token:
        try:
            daily = fetch_daily_via_graphql(token)
        except Exception as exc:
            print(f"[warn] GraphQL calendar failed ({exc}); falling back to HTML endpoint.")
    if len(daily) < 300:
        daily = fetch_daily_via_html()

    if len(daily) < 300:
        raise RuntimeError(f"Unexpectedly short contribution calendar ({len(daily)} days); aborting update.")

    return {
        "username": USERNAME,
        "public_repos": int(user.get("public_repos", len(repos))),
        "followers": int(user.get("followers", 0)),
        "languages": lang_totals,
        "daily": daily,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def load_data(offline: bool = False) -> dict:
    if offline:
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    data = fetch_telemetry()
    CACHE_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def compute_metrics(data: dict) -> dict:
    daily = data["daily"]
    total = sum(d["count"] for d in daily)
    active_days = sum(1 for d in daily if d["count"] > 0)
    longest, cur = 0, 0
    for d in daily:
        if d["count"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0

    raw_langs = data.get("languages", {})
    total_bytes = sum(raw_langs.values()) or 1
    top = []
    other = 0
    for idx, (k, v) in enumerate(sorted(raw_langs.items(), key=lambda x: x[1], reverse=True)):
        if idx < 4:
            top.append((k, round(v * 100 / total_bytes, 1)))
        else:
            other += v
    if other > 0:
        top.append(("Other", round(other * 100 / total_bytes, 1)))

    return {
        "total": total,
        "active_days": active_days,
        "longest_streak": longest,
        "public_repos": data["public_repos"],
        "langs": top,
        "synced_at": data["synced_at"],
    }


def render_svg(mode: str, m: dict) -> str:
    bg = "#F4EEE1" if mode == "light" else "#18181B"
    fg = "#18181B" if mode == "light" else "#F4EEE1"
    border = "#18181B" if mode == "light" else "#3F3F46"
    sub = "#52525B" if mode == "light" else "#A1A1AA"

    bar_x, bar_w = 32, 836
    cur_x = float(bar_x)
    rects, legend = [], []
    for idx, (name, pct) in enumerate(m["langs"]):
        w = (pct / 100.0) * bar_w
        if idx == len(m["langs"]) - 1:
            w = max(4.0, (bar_x + bar_w) - cur_x)
        col = LANG_COLORS.get(name, "#71717A")
        rects.append(f'<rect x="{cur_x:.1f}" y="128" width="{w:.1f}" height="12" rx="2" fill="{col}" />')
        cur_x += w
        lx = 32 + idx * 168
        legend.append(
            f'<circle cx="{lx + 5}" cy="160" r="4.5" fill="{col}" />'
            f'<text x="{lx + 15}" y="164" font-family="ui-monospace, Menlo, monospace" font-size="11.5" font-weight="700" fill="{fg}">{html.escape(name)} {pct:.1f}%</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="190" viewBox="0 0 900 190" fill="none" role="img" aria-label="GitHub activity summary for RajJasani">
  <rect x="4" y="4" width="892" height="182" rx="12" fill="{bg}" stroke="{border}" stroke-width="1.8" />
  <text x="32" y="34" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="700" fill="#3B5BFF" letter-spacing="1.2">GITHUB LEDGER // @RAJJASANI</text>
  <text x="868" y="34" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="11" fill="{sub}">SYNCED {m['synced_at']}</text>
  <line x1="32" y1="46" x2="868" y2="46" stroke="{fg}" stroke-opacity="0.16" stroke-width="1" />
  <text x="32" y="84" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="28" font-weight="800" fill="{fg}">{m['total']}</text>
  <text x="32" y="102" font-family="ui-monospace, Menlo, monospace" font-size="11" fill="{sub}">12-MO CONTRIBUTIONS</text>
  <text x="248" y="84" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="28" font-weight="800" fill="#3B5BFF">{m['active_days']}</text>
  <text x="248" y="102" font-family="ui-monospace, Menlo, monospace" font-size="11" fill="{sub}">ACTIVE DAYS</text>
  <text x="464" y="84" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="28" font-weight="800" fill="#FF5A36">{m['longest_streak']}d</text>
  <text x="464" y="102" font-family="ui-monospace, Menlo, monospace" font-size="11" fill="{sub}">LONGEST STREAK</text>
  <text x="680" y="84" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="28" font-weight="800" fill="#10B981">{m['public_repos']}</text>
  <text x="680" y="102" font-family="ui-monospace, Menlo, monospace" font-size="11" fill="{sub}">PUBLIC REPOS</text>
  {"".join(rects)}
  {"".join(legend)}
</svg>
'''
    ET.fromstring(svg)
    return svg


def main() -> None:
    offline = "--offline" in sys.argv
    metrics = compute_metrics(load_data(offline=offline))
    for mode in ("light", "dark"):
        (ASSETS_DIR / f"riso-stats-{mode}.svg").write_text(render_svg(mode, metrics), encoding="utf-8")
    print(f"Generated riso-stats SVGs: {metrics['total']} commits, {metrics['active_days']} active days")


if __name__ == "__main__":
    main()
