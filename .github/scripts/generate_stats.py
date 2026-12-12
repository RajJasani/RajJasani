#!/usr/bin/env python3
"""Generate self-hosted light & dark Risograph 2026 Year-in-Review & Stats SVGs for RajJasani."""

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

MONTH_ABBR = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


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
    target_year = data["synced_at"][:4]
    year_days = [d for d in daily if d["date"].startswith(f"{target_year}-")]
    if not year_days:
        year_days = daily

    total = sum(d["count"] for d in year_days)
    active_days = sum(1 for d in year_days if d["count"] > 0)
    peak_day = max(year_days, key=lambda d: d["count"])

    longest, cur = 0, 0
    for d in year_days:
        if d["count"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0

    # Monthly array (Jan..Dec)
    monthly = [0] * 12
    for d in year_days:
        m_idx = int(d["date"][5:7]) - 1
        monthly[m_idx] += d["count"]
    best_m_idx = max(range(12), key=lambda i: monthly[i])

    # Weekday breakdown (Mon..Sun)
    wd_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wd_counts = [0] * 7
    for d in year_days:
        wd = datetime.strptime(d["date"], "%Y-%m-%d").weekday()
        wd_counts[wd] += d["count"]

    # Top sprint
    bursts = []
    in_b, b_start, b_sum = False, 0, 0
    for i, d in enumerate(year_days):
        if d["count"] > 0:
            if not in_b:
                in_b, b_start, b_sum = True, i, d["count"]
            else:
                b_sum += d["count"]
        else:
            if in_b:
                bursts.append((i - b_start, b_sum))
                in_b = False
    if in_b:
        bursts.append((len(year_days) - b_start, b_sum))
    top_sprint = max(bursts, key=lambda x: x[1]) if bursts else (0, 0)

    # Languages
    raw_langs = data.get("languages", {})
    total_bytes = sum(raw_langs.values()) or 1
    top_langs = []
    other = 0
    for idx, (k, v) in enumerate(sorted(raw_langs.items(), key=lambda x: x[1], reverse=True)):
        if idx < 4:
            top_langs.append((k, round(v * 100 / total_bytes, 1)))
        else:
            other += v
    if other > 0:
        top_langs.append(("Other", round(other * 100 / total_bytes, 1)))

    return {
        "year": target_year,
        "total": total,
        "active_days": active_days,
        "avg_per_active": round(total / max(active_days, 1), 1),
        "peak_day_count": peak_day["count"],
        "peak_day_label": datetime.strptime(peak_day["date"], "%Y-%m-%d").strftime("%b %d"),
        "best_month_name": MONTH_NAMES[best_m_idx],
        "best_month_count": monthly[best_m_idx],
        "longest_streak": longest,
        "public_repos": data["public_repos"],
        "monthly": monthly,
        "weekdays": list(zip(wd_names, wd_counts)),
        "top_sprint_days": top_sprint[0],
        "top_sprint_count": top_sprint[1],
        "langs": top_langs,
        "synced_at": data["synced_at"],
    }


def render_recap_svg(mode: str, m: dict) -> str:
    bg = "#F4EEE1" if mode == "light" else "#18181B"
    card = "#FFFFFF" if mode == "light" else "#202026"
    fg = "#18181B" if mode == "light" else "#F4EEE1"
    border = "#18181B" if mode == "light" else "#3F3F46"
    sub = "#52525B" if mode == "light" else "#A1A1AA"
    track = "#E7E1D3" if mode == "light" else "#2A2A32"

    # 4 Colorful KPI cards (y=64..152)
    kpis = [
        ("#3B5BFF", str(m["total"]), f"{m['year']} CONTRIBUTIONS", f"{m['avg_per_active']} avg / active day"),
        ("#FF5A36", str(m["best_month_count"]), f"PEAK MONTH ({m['best_month_name'].upper()})", f"{m['active_days']} active days"),
        ("#F59E0B", str(m["peak_day_count"]), "PEAK SINGLE DAY", f"{m['peak_day_label']} sprint high"),
        ("#10B981", str(m["public_repos"]), "PUBLIC REPOS", f"{m['longest_streak']}d longest streak"),
    ]
    kpi_svg = []
    for i, (accent, val, label, sub_txt) in enumerate(kpis):
        kx = 28 + i * 214
        kpi_svg.append(
            f'<rect x="{kx + 3}" y="67" width="198" height="88" rx="10" fill="{accent}" />'
            f'<rect x="{kx}" y="64" width="198" height="88" rx="10" fill="{card}" stroke="{border}" stroke-width="1.5" />'
            f'<circle cx="{kx + 18}" cy="82" r="4.5" fill="{accent}" />'
            f'<text x="{kx + 29}" y="86" font-family="ui-monospace, Menlo, monospace" font-size="10" font-weight="700" fill="{sub}">{html.escape(label)}</text>'
            f'<text x="{kx + 16}" y="122" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="30" font-weight="800" fill="{fg}">{html.escape(val)}</text>'
            f'<text x="{kx + 16}" y="140" font-family="ui-monospace, Menlo, monospace" font-size="10.5" fill="{sub}">{html.escape(sub_txt)}</text>'
        )

    # Monthly bar chart (left card: x=28..484, y=172..344)
    max_mon = max(m["monthly"]) or 1
    mon_colors = ["#3B5BFF", "#10B981", "#F59E0B", "#FF5A36"]
    mon_svg = []
    for i, cnt in enumerate(m["monthly"]):
        bx = 48 + i * 35
        if cnt > 0:
            bh = max(6.0, (cnt / max_mon) * 96.0)
            by = 308.0 - bh
            col = mon_colors[i % 4]
            mon_svg.append(
                f'<rect x="{bx}" y="{by:.1f}" width="22" height="{bh:.1f}" rx="4" fill="{col}">'
                f'<animate attributeName="height" from="0" to="{bh:.1f}" dur="0.8s" fill="freeze" />'
                f'<animate attributeName="y" from="308" to="{by:.1f}" dur="0.8s" fill="freeze" />'
                f'</rect>'
            )
            mon_svg.append(
                f'<text x="{bx + 11}" y="{by - 5:.1f}" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="700" fill="{fg}">{cnt}</text>'
            )
        else:
            mon_svg.append(f'<rect x="{bx}" y="304" width="22" height="4" rx="2" fill="{track}" />')
        mon_svg.append(
            f'<text x="{bx + 11}" y="325" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="10" font-weight="700" fill="{sub}">{MONTH_ABBR[i]}</text>'
        )

    # Weekday horizontal bars (right card: x=504..872, y=172..344)
    max_wd = max(c for _, c in m["weekdays"]) or 1
    wd_colors = ["#3B5BFF", "#3B5BFF", "#10B981", "#F59E0B", "#10B981", "#FF5A36", "#3B5BFF"]
    wd_svg = []
    for i, (day_lbl, cnt) in enumerate(m["weekdays"]):
        wy = 204 + i * 19
        bar_max = 228.0
        bw = max(4.0, (cnt / max_wd) * bar_max) if cnt > 0 else 4.0
        col = wd_colors[i]
        wd_svg.append(
            f'<text x="522" y="{wy + 10}" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="{sub}">{day_lbl}</text>'
            f'<rect x="556" y="{wy}" width="{bar_max:.0f}" height="11" rx="3" fill="{track}" />'
            f'<rect x="556" y="{wy}" width="{bw:.1f}" height="11" rx="3" fill="{col}" />'
            f'<text x="854" y="{wy + 10}" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="{fg}">{cnt}</text>'
        )

    # Bottom language bar + legend (y=360..418)
    bar_x, bar_w = 28, 844
    cur_x = float(bar_x)
    lang_rects, lang_legend = [], []
    for idx, (name, pct) in enumerate(m["langs"]):
        w = (pct / 100.0) * bar_w
        if idx == len(m["langs"]) - 1:
            w = max(4.0, (bar_x + bar_w) - cur_x)
        col = LANG_COLORS.get(name, "#71717A")
        lang_rects.append(f'<rect x="{cur_x:.1f}" y="374" width="{w:.1f}" height="12" rx="2" fill="{col}" />')
        cur_x += w
        lx = 28 + idx * 145
        lang_legend.append(
            f'<circle cx="{lx + 5}" cy="404" r="4.5" fill="{col}" />'
            f'<text x="{lx + 14}" y="408" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="700" fill="{fg}">{html.escape(name)} {pct:.1f}%</text>'
        )

    sprint_badge = f"TOP SPRINT: {m['top_sprint_count']} IN {m['top_sprint_days']}D"

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="430" viewBox="0 0 900 430" fill="none" role="img" aria-label="2026 Year in Review for RajJasani: {m['total']} contributions, {m['active_days']} active days, peak month {m['best_month_name']} ({m['best_month_count']}), peak day {m['peak_day_count']}.">
  <rect x="4" y="4" width="892" height="422" rx="14" fill="{bg}" stroke="{border}" stroke-width="2" />

  <!-- Header -->
  <circle cx="34" cy="33" r="5.5" fill="#3B5BFF" />
  <circle cx="48" cy="33" r="5.5" fill="#FF5A36" />
  <circle cx="62" cy="33" r="5.5" fill="#F59E0B" />
  <circle cx="76" cy="33" r="5.5" fill="#10B981" />
  <text x="92" y="37" font-family="ui-monospace, Menlo, monospace" font-size="12" font-weight="700" fill="{fg}" letter-spacing="1.2">{m['year']} YEAR IN REVIEW // @RAJJASANI</text>
  <rect x="720" y="20" width="152" height="24" rx="6" fill="{card}" stroke="{border}" stroke-width="1.2" />
  <text x="796" y="36" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="#3B5BFF">SYNCED {m['synced_at']}</text>

  <!-- KPI Row -->
  {"".join(kpi_svg)}

  <!-- Monthly Bar Chart Card -->
  <rect x="28" y="170" width="458" height="174" rx="10" fill="{card}" stroke="{border}" stroke-width="1.4" />
  <text x="46" y="193" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="{sub}" letter-spacing="0.9">MONTHLY OUTPUT ({m['year']})</text>
  <text x="468" y="193" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="#FF5A36">BEST: {m['best_month_name'].upper()} ({m['best_month_count']})</text>
  {"".join(mon_svg)}

  <!-- Weekday Rhythm Card -->
  <rect x="504" y="170" width="368" height="174" rx="10" fill="{card}" stroke="{border}" stroke-width="1.4" />
  <text x="522" y="193" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="{sub}" letter-spacing="0.9">WEEKDAY RHYTHM</text>
  {"".join(wd_svg)}

  <!-- Language Share + Top Sprint -->
  <text x="28" y="365" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="700" fill="{sub}" letter-spacing="0.9">LANGUAGE MIX (PUBLIC REPOS)</text>
  {"".join(lang_rects)}
  {"".join(lang_legend)}
  <rect x="738" y="394" width="134" height="20" rx="5" fill="#10B981" fill-opacity="0.18" stroke="#10B981" stroke-width="1" />
  <text x="805" y="407.5" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="700" fill="#10B981">{html.escape(sprint_badge)}</text>
</svg>
'''
    ET.fromstring(svg)
    return svg


def main() -> None:
    offline = "--offline" in sys.argv
    metrics = compute_metrics(load_data(offline=offline))
    for mode in ("light", "dark"):
        (ASSETS_DIR / f"riso-recap-{mode}.svg").write_text(render_recap_svg(mode, metrics), encoding="utf-8")
    print(
        f"Generated riso-recap SVGs ({metrics['year']}): "
        f"{metrics['total']} commits, {metrics['active_days']} active days, "
        f"best month={metrics['best_month_name']} ({metrics['best_month_count']})"
    )


if __name__ == "__main__":
    main()
