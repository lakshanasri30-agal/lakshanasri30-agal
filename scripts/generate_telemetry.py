#!/usr/bin/env python3
"""Generate self-hosted SVG telemetry for a GitHub profile.

Reads PUBLIC data from the GitHub REST API (standard library only) and writes:
  assets/oscilloscope-stats.svg  - commit cadence as an oscilloscope waveform,
                                   repo count and top languages
  assets/system-status.svg       - build focus, active repos, last sync time

Environment variables (all optional):
  GH_USERNAME   GitHub user to read   (default: lakshanasri30-agal)
  GITHUB_TOKEN  raises the API rate limit; provided automatically in Actions
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "lakshanasri30-agal")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
API = "https://api.github.com"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
WINDOW_DAYS = 30
MAX_LANG_REPOS = 40

# Palette
BG, GRID, BLUE, CYAN = "#060D1A", "#1D63FF", "#1D63FF", "#00E5FF"
TEXT, DIM = "#E6F1FF", "#6E8FC9"


# --------------------------------------------------------------------------
# GitHub API
# --------------------------------------------------------------------------
def api_get(path, retries=3):
    url = path if path.startswith("http") else API + path
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-telemetry",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            retryable = err.code in (429, 500, 502, 503, 504)
            if retryable and attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            raise
        except urllib.error.URLError:
            if attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            raise


def parse_ts(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def collect():
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=WINDOW_DAYS)

    user = api_get(f"/users/{USERNAME}")
    repos = api_get(f"/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed")
    own = [r for r in repos if not r.get("fork")]
    own.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)

    # Languages: real byte counts per repo, falling back to the primary language
    langs = Counter()
    for repo in own[:MAX_LANG_REPOS]:
        try:
            data = api_get(repo["languages_url"])
            langs.update(data)
        except (urllib.error.URLError, KeyError):
            if repo.get("language"):
                langs[repo["language"]] += 1

    # Commit cadence: PushEvents from the public events feed (GitHub keeps ~90 days)
    daily = Counter()
    try:
        events = api_get(f"/users/{USERNAME}/events/public?per_page=100")
        for ev in events:
            if ev.get("type") != "PushEvent":
                continue
            created = parse_ts(ev["created_at"])
            if created < since:
                continue
            payload = ev.get("payload", {})
            count = payload.get("distinct_size", payload.get("size", 1)) or 1
            daily[created.date()] += count
    except urllib.error.URLError:
        pass

    series = []
    for i in range(WINDOW_DAYS):
        day = (since + timedelta(days=i + 1)).date()
        series.append(daily.get(day, 0))

    active = [
        r for r in own
        if r.get("pushed_at") and parse_ts(r["pushed_at"]) >= since
    ]
    return {
        "now": now,
        "public_repos": user.get("public_repos", len(repos)),
        "own_repos": len(own),
        "active_repos": len(active),
        "focus": own[0]["name"] if own else "no public repositories yet",
        "langs": langs,
        "series": series,
        "commits_30d": sum(series),
        "active_days": sum(1 for c in series if c > 0),
    }


# --------------------------------------------------------------------------
# SVG helpers
# --------------------------------------------------------------------------
STYLE = f"""<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}}
.sweep{{stroke-dasharray:1000;animation:draw 6s ease-in-out infinite}}
@keyframes draw{{0%{{stroke-dashoffset:1000}}60%,100%{{stroke-dashoffset:0}}}}
.scan{{animation:scan 6s linear infinite}}
@keyframes scan{{from{{transform:translateX(0)}}to{{transform:translateX(560px)}}}}
.led{{animation:led 2s ease-in-out infinite}}
@keyframes led{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
@media (prefers-reduced-motion:reduce){{.sweep,.scan,.led{{animation:none!important}}}}
</style>"""

DEFS = f"""<defs>
<pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}" stroke-opacity=".18"/></pattern>
<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""


def short(text, limit):
    return text if len(text) <= limit else text[: limit - 1] + "…"


def waveform(series, x0, y0, w, h, base_frac=0.55):
    """ECG-like trace: one beat per day, R-peak height grows with commit count."""
    template = [
        (0, 0), (.10, 0), (.16, .15), (.22, 0), (.34, 0), (.38, -.2), (.44, 1.0),
        (.50, -.35), (.56, 0), (.70, 0), (.78, .25), (.86, 0), (1, 0),
    ]
    seg = w / len(series)
    base = y0 + h * base_frac
    max_amp = h * 0.46
    pts = []
    for i, count in enumerate(series):
        amp = 5 if count == 0 else min(max_amp, 14 + 16 * count ** 0.5)
        for fx, dy in template:
            pts.append((x0 + (i + fx) * seg, base - dy * amp))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


# --------------------------------------------------------------------------
# Oscilloscope card
# --------------------------------------------------------------------------
def render_oscilloscope(d):
    W, H = 900, 340
    sx, sy, sw, sh = 30, 62, 560, 232            # CRT "screen"
    panel_x = 620
    path = waveform(d["series"], sx, sy, sw, sh)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="t d">']
    out.append(f'<title id="t">{escape(USERNAME)} commit oscilloscope</title>')
    out.append(
        f'<desc id="d">Waveform of public commit activity over the last {WINDOW_DAYS} days: '
        f'{d["commits_30d"]} commits on {d["active_days"]} active days, '
        f'{d["public_repos"]} public repositories.</desc>'
    )
    out += [DEFS, STYLE]
    out.append(f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>')
    out.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{BLUE}" stroke-opacity=".6"/>')
    out.append(f'<text x="30" y="34" font-size="14" font-weight="700" letter-spacing="3" fill="{TEXT}">BIOMETRIC OSCILLOSCOPE</text>')
    out.append(f'<text x="{W-30}" y="34" font-size="11" text-anchor="end" fill="{DIM}">CH1 · COMMITS/DAY · {WINDOW_DAYS}D · 1 BEAT = 1 DAY</text>')
    out.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10" fill="#040A14" stroke="{BLUE}" stroke-opacity=".7"/>')
    out.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10" fill="url(#g)"/>')
    # centre crosshair ticks
    cy = sy + sh * 0.55
    out.append(f'<path d="M{sx} {cy:.1f}H{sx+sw}" stroke="{BLUE}" stroke-opacity=".35"/>')
    out.append(f'<clipPath id="screen"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10"/></clipPath>')
    out.append('<g clip-path="url(#screen)">')
    out.append(f'<path d="{path}" pathLength="1000" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-width="6" stroke-linejoin="round" filter="url(#glow)"/>')
    out.append(f'<path class="sweep" d="{path}" pathLength="1000" fill="none" stroke="{CYAN}" stroke-width="2" stroke-linejoin="round"/>')
    out.append(f'<rect class="scan" x="{sx}" y="{sy}" width="3" height="{sh}" fill="{CYAN}" fill-opacity=".35"/>')
    out.append('</g>')
    stamp = d["now"].strftime("%Y-%m-%d")
    out.append(f'<text x="{sx}" y="{sy+sh+22}" font-size="10" fill="{DIM}">source: GitHub public events · refreshed {stamp} UTC</text>')

    # Right panel: numbers
    def stat(y, label, value):
        out.append(f'<text x="{panel_x}" y="{y}" font-size="10" letter-spacing="2" fill="{DIM}">{label}</text>')
        out.append(f'<text x="{panel_x}" y="{y+26}" font-size="26" font-weight="700" fill="{CYAN}">{value}</text>')

    stat(78, "PUBLIC REPOS", d["public_repos"])
    out.append(f'<text x="{panel_x+90}" y="104" font-size="11" fill="{DIM}">{d["own_repos"]} original</text>')
    stat(132, "COMMITS · 30D", d["commits_30d"])
    out.append(f'<text x="{panel_x+90}" y="158" font-size="11" fill="{DIM}">{d["active_days"]} active days</text>')

    # Languages
    out.append(f'<text x="{panel_x}" y="198" font-size="10" letter-spacing="2" fill="{DIM}">TOP LANGUAGES</text>')
    total = sum(d["langs"].values())
    top = d["langs"].most_common(4)
    if not top:
        out.append(f'<text x="{panel_x}" y="224" font-size="12" fill="{DIM}">no language data</text>')
    for i, (name, count) in enumerate(top):
        y = 214 + i * 24
        pct = 100 * count / total
        label_pct = "<1%" if pct < 1 else f"{pct:.0f}%"
        out.append(f'<text x="{panel_x}" y="{y+9}" font-size="11" fill="{TEXT}">{escape(short(name, 12))}</text>')
        out.append(f'<rect x="{panel_x+100}" y="{y}" width="90" height="8" rx="4" fill="#0A1630"/>')
        out.append(f'<rect x="{panel_x+100}" y="{y}" width="{max(3, 90*pct/100):.1f}" height="8" rx="4" fill="{BLUE}"/>')
        out.append(f'<text x="{panel_x+220}" y="{y+9}" font-size="11" text-anchor="end" fill="{DIM}">{escape(label_pct)}</text>')
    out.append('</svg>')
    return "\n".join(out)


# --------------------------------------------------------------------------
# Status card
# --------------------------------------------------------------------------
def render_status(d):
    W, H = 900, 210
    rows = [
        ("IDENTITY", "CS & AI undergraduate"),
        ("BUILD FOCUS", short(d["focus"], 40)),
        ("ACTIVE REPOS (30D)", f'{d["active_repos"]} of {d["own_repos"]} original'),
        ("LAST SYNC (UTC)", d["now"].strftime("%Y-%m-%d %H:%M")),
    ]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="t d">']
    out.append(f'<title id="t">{escape(USERNAME)} system status</title>')
    out.append('<desc id="d">Telemetry card showing build focus, active repositories and last automated sync time.</desc>')
    out += [DEFS, STYLE]
    out.append(f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/><rect width="{W}" height="{H}" rx="16" fill="url(#g)"/>')
    out.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{BLUE}" stroke-opacity=".6"/>')
    out.append(f'<text x="30" y="40" font-size="14" font-weight="700" letter-spacing="3" fill="{TEXT}">SYSTEM STATUS</text>')
    out.append(f'<circle class="led" cx="{W-120}" cy="35" r="5" fill="{CYAN}" filter="url(#glow)"/>')
    out.append(f'<text x="{W-106}" y="40" font-size="12" letter-spacing="2" fill="{CYAN}">ONLINE</text>')
    out.append(f'<path d="M30 58H{W-30}" stroke="{BLUE}" stroke-opacity=".5"/>')
    for i, (label, value) in enumerate(rows):
        y = 94 + i * 34
        out.append(f'<text x="30" y="{y}" font-size="12" letter-spacing="2" fill="{DIM}">{label}</text>')
        out.append(f'<text x="300" y="{y}" font-size="16" fill="{TEXT}">{escape(value)}</text>')
    out.append('</svg>')
    return "\n".join(out)


def main():
    try:
        data = collect()
    except Exception as err:  # keep the previous SVGs if the API is unavailable
        print(f"telemetry: could not read GitHub API ({err}); leaving assets unchanged", file=sys.stderr)
        sys.exit(1)
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "oscilloscope-stats.svg").write_text(render_oscilloscope(data), encoding="utf-8")
    (ASSETS / "system-status.svg").write_text(render_status(data), encoding="utf-8")
    print(
        f"telemetry: {data['public_repos']} repos, {data['commits_30d']} commits/30d, "
        f"{data['active_days']} active days, focus={data['focus']}"
    )


if __name__ == "__main__":
    main()
