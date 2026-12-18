#!/usr/bin/env python3
"""Generate the "mixtape" profile cards as self-hosted SVGs (standard library only).

Writes to assets/:
  mixtape-header.svg   cassette, tracklist and 52-week contribution bars
  liner-notes.svg      name, short bio, avatar
  side-b-tracks.svg    top repositories
  genres.svg           most-used languages
  equalizer.svg        26-week bars plus streak statistics

Data comes from the public GitHub REST API. If GITHUB_TOKEN is set (it is, inside
GitHub Actions) the real contribution calendar is read through GraphQL; otherwise
the script falls back to the public push-events feed.

Edit the CONFIG block below to change the tracklist order or the bio.
"""
import base64
import json
import os
import sys
import textwrap
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

# ------------------------------------------------------------------ CONFIG
USERNAME = os.environ.get("GH_USERNAME", "lakshanasri30-agal")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
DISPLAY_NAME = "Lakshanasri"
BIO = ("CSBS & AI interested undergraduate building intelligent software, "
       "from web apps to embedded systems. Open to AI, software and research internships.")
# Repos shown first, in this order. Names that do not exist are skipped.
TRACKLIST = [
    "Truthlens",
    "Audiohope-AI",
    "Data-Analyser-for-Jwellery-main",
    "social-media-trend-prediction-dashboard",
    "FIXMYCITY",
    "Suprise-Planner",
]
# -------------------------------------------------------------------------

API = "https://api.github.com"
ASSETS = Path(__file__).resolve().parent.parent / "assets"

CREAM, INK, BLUE = "#F3EBD7", "#1B2433", "#2F6FC4"
MUTED, DARK, PANEL, GREEN = "#7A8296", "#0D1117", "#161B22", "#3FB950"
FONT = 'ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace'

LANG_COLOR = {
    "TypeScript": "#3178C6", "JavaScript": "#A8921C", "HTML": "#E34C26",
    "CSS": "#7A4FB5", "Python": "#3572A5", "Java": "#B07219", "C++": "#D6336C",
    "C": "#555555", "Jupyter Notebook": "#DA5B0B", "Vue": "#2FA372",
    "Shell": "#4E9A2E", "Markdown": "#083FA1",
}
LANG_ABBR = {
    "TypeScript": "TS", "JavaScript": "JS", "HTML": "H5", "CSS": "CS",
    "Python": "PY", "Java": "JV", "C++": "C+", "C": "C", "Jupyter Notebook": "NB",
    "Vue": "V", "Shell": "SH", "Markdown": "MD",
}


# --------------------------------------------------------------- API layer
def _request(url, data=None, accept="application/vnd.github+json", retries=3):
    headers = {"Accept": accept, "User-Agent": f"{USERNAME}-mixtape",
               "X-GitHub-Api-Version": "2022-11-28"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    if data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode("utf-8")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.read(), resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as err:
            if err.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            raise
        except urllib.error.URLError:
            if attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            raise


def api_get(path):
    url = path if path.startswith("http") else API + path
    body, _ = _request(url)
    return json.loads(body.decode("utf-8"))


def parse_ts(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def fetch_calendar():
    """Real contribution calendar via GraphQL -> ({date: count}, total) or None."""
    if not TOKEN:
        return None
    query = ('query($u:String!){user(login:$u){contributionsCollection{'
             'contributionCalendar{totalContributions weeks{contributionDays'
             '{date contributionCount}}}}}}')
    try:
        body, _ = _request(API + "/graphql", {"query": query, "variables": {"u": USERNAME}})
        payload = json.loads(body.decode("utf-8"))
        cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    except (urllib.error.URLError, KeyError, TypeError, ValueError):
        return None
    days = {}
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            days[date.fromisoformat(day["date"])] = day["contributionCount"]
    return days, cal["totalContributions"]


def events_calendar():
    """Fallback: public push events (GitHub keeps roughly 90 days)."""
    days = Counter()
    try:
        for ev in api_get(f"/users/{USERNAME}/events/public?per_page=100"):
            if ev.get("type") == "PushEvent":
                payload = ev.get("payload", {})
                days[parse_ts(ev["created_at"]).date()] += (
                    payload.get("distinct_size", payload.get("size", 1)) or 1)
    except urllib.error.URLError:
        pass
    return dict(days), sum(days.values())


def week_totals(days, today, weeks=52):
    """Sum contributions per week (Sunday-start), oldest first."""
    start_of_this_week = today - timedelta(days=(today.weekday() + 1) % 7)
    totals = []
    for w in range(weeks - 1, -1, -1):
        ws = start_of_this_week - timedelta(weeks=w)
        totals.append(sum(days.get(ws + timedelta(days=i), 0) for i in range(7)))
    return totals


def streaks(days, today):
    ordered = sorted(d for d in days if d <= today)
    longest = run = 0
    prev = None
    for d in ordered:
        if days[d] > 0:
            run = run + 1 if prev and (d - prev).days == 1 and days.get(prev, 0) > 0 else 1
            longest = max(longest, run)
        else:
            run = 0
        prev = d
    current = 0
    cursor = today if days.get(today, 0) > 0 else today - timedelta(days=1)
    while days.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest


def fetch_avatar(url):
    try:
        sep = "&" if "?" in url else "?"
        body, ctype = _request(f"{url}{sep}s=200", accept="image/*")
        mime = ctype.split(";")[0] or "image/png"
        return f"data:{mime};base64,{base64.b64encode(body).decode('ascii')}"
    except Exception:
        return None


def collect():
    today = datetime.now(timezone.utc).date()
    user = api_get(f"/users/{USERNAME}")
    repos = api_get(f"/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed")
    own = [r for r in repos if not r.get("fork") and r["name"].lower() != USERNAME.lower()]

    by_name = {r["name"].lower(): r for r in own}
    tracks = [by_name[n.lower()] for n in TRACKLIST if n.lower() in by_name]
    rest = [r for r in own if r not in tracks and not r.get("archived")]
    rest.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    tracks += rest
    tracks = tracks[:8]

    live = [r for r in own if not r.get("archived")]
    live.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    playing = live[0] if live else (own[0] if own else None)

    langs = Counter()
    for repo in own[:40]:
        try:
            langs.update(api_get(repo["languages_url"]))
        except (urllib.error.URLError, KeyError):
            if repo.get("language"):
                langs[repo["language"]] += 1

    cal = fetch_calendar()
    source = "contribution calendar"
    if cal is None:
        cal, source = events_calendar(), "recent push events"
    days, total = cal
    cur, longest = streaks(days, today)
    return {
        "user": user, "name": user.get("name") or DISPLAY_NAME,
        "avatar": fetch_avatar(user["avatar_url"]) if user.get("avatar_url") else None,
        "tracks": tracks, "playing": playing, "langs": langs,
        "weeks": week_totals(days, today), "total": total,
        "current": cur, "longest": longest, "repo_count": len(own),
        "source": source, "year": today.year, "pending": False,
    }


# ------------------------------------------------------------- SVG helpers
def short(text, n):
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def svg_open(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" '
            f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title>'
            f'<desc id="d">{escape(desc)}</desc>'
            f'<style>text{{font-family:{FONT}}}'
            '.reel{transform-box:fill-box;transform-origin:center;animation:spin 5s linear infinite}'
            '@keyframes spin{to{transform:rotate(360deg)}}'
            '.prog{transform-box:fill-box;transform-origin:left center;animation:prog 12s linear infinite}'
            '@keyframes prog{from{transform:scaleX(.08)}to{transform:scaleX(1)}}'
            '@media (prefers-reduced-motion:reduce){.reel,.prog{animation:none!important}}'
            '</style>')


def shell(w, h, title):
    return [
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="{CREAM}" stroke="{BLUE}" stroke-width="2"/>',
        f'<rect x="1" y="1" width="{w-2}" height="28" rx="10" fill="{BLUE}"/>',
        f'<rect x="1" y="16" width="{w-2}" height="13" fill="{BLUE}"/>',
        f'<rect x="16" y="9" width="11" height="11" rx="2" fill="{CREAM}" fill-opacity=".9"/>',
        f'<text x="38" y="19.5" font-size="11" font-weight="700" letter-spacing="2" fill="{CREAM}">{escape(title)}</text>',
    ]


def lang_icon(x, y, lang, size=20):
    color = LANG_COLOR.get(lang, "#6E8FC9")
    abbr = LANG_ABBR.get(lang, (lang or "—")[:2].upper())
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="4" fill="{color}"/>'
            f'<text x="{x+size/2}" y="{y+size/2+3.5}" font-size="{size*0.42:.1f}" font-weight="700" '
            f'text-anchor="middle" fill="#fff">{escape(abbr)}</text>')


def top_lang(langs):
    return langs.most_common(1)[0][0] if langs else "Code"


def avatar_markup(cx, cy, r, d, clip_id):
    out = [f'<clipPath id="{clip_id}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>']
    if d["avatar"]:
        out.append(f'<image href="{d["avatar"]}" x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" '
                   f'clip-path="url(#{clip_id})" preserveAspectRatio="xMidYMid slice"/>')
    else:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BLUE}"/>'
                   f'<text x="{cx}" y="{cy+r*0.35:.1f}" font-size="{r*1.0:.0f}" font-weight="700" '
                   f'text-anchor="middle" fill="{CREAM}">{escape(d["name"][:1].upper())}</text>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BLUE}" stroke-width="3"/>')
    return out


def bars(values, x0, base, width, max_h, color, accent=None, accent_n=0, min_h=2):
    n = len(values)
    step = width / n
    bw = step * 0.72
    peak = max(values) if max(values) > 0 else 1
    out = []
    for i, v in enumerate(values):
        h = max(min_h, max_h * v / peak) if v > 0 else min_h
        col = accent if (accent and i >= n - accent_n) else color
        op = 1 if v > 0 else 0.35
        out.append(f'<rect x="{x0 + i*step:.1f}" y="{base-h:.1f}" width="{bw:.1f}" height="{h:.1f}" '
                   f'rx="1.5" fill="{col}" fill-opacity="{op}"/>')
    return out


def stars_or_lang(repo):
    if repo.get("stargazers_count", 0) > 0:
        return f'★ {repo["stargazers_count"]}'
    return repo.get("language") or ""


# --------------------------------------------------------------- renderers
def render_header(d):
    W, H = 800, 356
    year = d["year"]
    side = top_lang(d["langs"]).upper()
    out = [svg_open(W, H, f'{d["name"]} mixtape',
                    "Cassette tape with the profile name, a tracklist of repositories and 52 weeks of contribution bars.")]
    out.append(f'<rect width="{W}" height="{H}" rx="16" fill="{DARK}"/>')
    # cassette
    out.append(f'<rect x="30" y="26" width="390" height="190" rx="14" fill="{PANEL}" stroke="#30363D"/>')
    out.append(f'<rect x="48" y="42" width="354" height="104" rx="8" fill="{CREAM}" stroke="{BLUE}" stroke-width="2"/>')
    out.append(f'<rect x="49" y="43" width="352" height="22" rx="7" fill="{BLUE}"/><rect x="49" y="55" width="352" height="10" fill="{BLUE}"/>')
    out.append(f'<text x="62" y="58" font-size="9.5" font-weight="700" letter-spacing="2" fill="{CREAM}">SIDE A · {escape(short(side, 18))}</text>')
    out.append(f'<text x="62" y="98" font-size="22" font-weight="700" fill="{INK}">{escape(short(d["name"], 18))}</text>')
    out.append(f'<text x="62" y="118" font-size="11" fill="{MUTED}">Greatest hits, {year}</text>')
    out += avatar_markup(362, 96, 26, d, "av-h")
    # tape window + reels
    out.append(f'<rect x="120" y="154" width="210" height="46" rx="23" fill="#0A0E14" stroke="#30363D"/>')
    for cx in (152, 298):
        out.append(f'<circle cx="{cx}" cy="177" r="15" fill="#E8E1CC"/>')
        spokes = "".join(f'<path d="M{cx} 177 L{cx+10:.1f} 177" stroke="{INK}" stroke-width="2.5" '
                         f'transform="rotate({a} {cx} 177)"/>' for a in range(0, 360, 60))
        out.append(f'<g class="reel">{spokes}</g><circle cx="{cx}" cy="177" r="4" fill="{PANEL}"/>')
    out.append(f'<path d="M167 190 L283 190" stroke="#30363D" stroke-width="2"/>')
    for sx, sy in ((44, 206), (406, 206)):
        out.append(f'<circle cx="{sx}" cy="{sy}" r="3" fill="#30363D"/>')
    # now playing
    p = d["playing"]
    out.append(f'<text x="30" y="240" font-size="9" letter-spacing="2" fill="{GREEN}">▶ NOW PLAYING</text>')
    if p:
        out.append(f'<text x="30" y="258" font-size="15" font-weight="700" fill="#E6EDF3">{escape(short(p["name"], 30))}</text>')
        out.append(f'<text x="420" y="258" font-size="10" text-anchor="end" fill="{MUTED}">{escape(stars_or_lang(p))}</text>')
    out.append(f'<rect x="30" y="268" width="390" height="4" rx="2" fill="#30363D"/>')
    out.append(f'<rect class="prog" x="30" y="268" width="390" height="4" rx="2" fill="{BLUE}"/>')
    # tracklist
    out.append(f'<text x="462" y="40" font-size="9" letter-spacing="2" fill="{GREEN}">TRACKLIST</text>')
    for i, r in enumerate(d["tracks"][:8]):
        y = 56 + i * 24
        out.append(f'<text x="462" y="{y+13}" font-size="10" fill="{MUTED}">{i+1:02d}</text>')
        out.append(lang_icon(490, y, r.get("language"), 18))
        out.append(f'<text x="518" y="{y+13}" font-size="12" font-weight="700" fill="#E6EDF3">{escape(short(r["name"], 26))}</text>')
        out.append(f'<text x="770" y="{y+13}" font-size="10" text-anchor="end" fill="{MUTED}">{escape(stars_or_lang(r))}</text>')
    # 52-week bars
    out += bars(d["weeks"], 30, 330, 740, 42, BLUE)
    caption = ("awaiting first sync" if d["pending"]
               else f'equalizer: 52 weeks of contributions · {d["total"]} total')
    out.append(f'<text x="30" y="346" font-size="9" fill="{MUTED}">{escape(caption)}</text>')
    out.append(f'<text x="770" y="346" font-size="9" text-anchor="end" fill="{MUTED}">@{escape(USERNAME)}</text>')
    out.append('</svg>')
    return "\n".join(out)


def render_liner(d):
    W, H = 800, 168
    out = [svg_open(W, H, "Liner notes", f'{d["name"]}: short bio and avatar.')]
    out += shell(W, H, "LINER NOTES")
    out.append(f'<text x="28" y="72" font-size="28" font-weight="700" fill="{INK}">{escape(short(d["name"], 24))}</text>')
    lines = textwrap.wrap(BIO, 58)[:3]
    for i, line in enumerate(lines):
        out.append(f'<text x="28" y="{98+i*17}" font-size="12.5" fill="#4A5468">{escape(line)}</text>')
    p = d["playing"]
    focus = f' · working on {p["name"]} now' if p else ""
    out.append(f'<text x="28" y="{H-16}" font-size="10" fill="{MUTED}">github · {escape(USERNAME)} · {d["repo_count"]} repositories{escape(focus)}</text>')
    out += avatar_markup(716, 98, 46, d, "av-l")
    out.append('</svg>')
    return "\n".join(out)


def render_side_b(d):
    rows = d["tracks"][:6]
    W, H = 800, 44 + max(1, len(rows)) * 40 + 10
    out = [svg_open(W, H, "Side B: top tracks", "Top repositories with language icon, description and stars.")]
    out += shell(W, H, "SIDE B · TOP TRACKS")
    for i, r in enumerate(rows):
        y = 42 + i * 40
        if i:
            out.append(f'<path d="M20 {y} H{W-20}" stroke="#DCD3BB"/>')
        out.append(f'<text x="24" y="{y+25}" font-size="10" fill="{MUTED}">{i+1:02d}</text>')
        out.append(lang_icon(58, y+10, r.get("language"), 20))
        out.append(f'<text x="92" y="{y+25}" font-size="13" font-weight="700" fill="{INK}">{escape(short(r["name"], 30))}</text>')
        desc = r.get("description") or r.get("language") or ""
        out.append(f'<text x="380" y="{y+25}" font-size="11" fill="{MUTED}">{escape(short(desc, 46))}</text>')
        star = r.get("stargazers_count", 0)
        if star > 0:
            out.append(f'<text x="776" y="{y+25}" font-size="11" font-weight="700" text-anchor="end" fill="{BLUE}">★ {star}</text>')
    out.append('</svg>')
    return "\n".join(out)


def render_genres(d):
    top = d["langs"].most_common(5)
    total = sum(d["langs"].values()) or 1
    W, H = 800, 44 + max(1, len(top)) * 34 + 10
    out = [svg_open(W, H, "Genres", "Most-used programming languages across public repositories.")]
    out += shell(W, H, "GENRES")
    if not top:
        out.append(f'<text x="24" y="70" font-size="12" fill="{MUTED}">no language data yet</text>')
    for i, (lang, count) in enumerate(top):
        y = 40 + i * 34
        pct = 100 * count / total
        filled = max(1, round(pct / 5))
        out.append(lang_icon(24, y+6, lang, 20))
        out.append(f'<text x="56" y="{y+21}" font-size="13" font-weight="700" fill="{INK}">{escape(lang)}</text>')
        for s in range(20):
            col = LANG_COLOR.get(lang, "#6E8FC9") if s < filled else "#DCD3BB"
            out.append(f'<rect x="{230 + s*20}" y="{y+7}" width="16" height="16" rx="2" fill="{col}"/>')
        label = "<1%" if pct < 1 else f"{pct:.0f}%"
        out.append(f'<text x="776" y="{y+21}" font-size="12" text-anchor="end" fill="#4A5468">{label}</text>')
    out.append('</svg>')
    return "\n".join(out)


def render_equalizer(d):
    W, H = 800, 214
    out = [svg_open(W, H, "Equalizer", "Contribution bars for the last 26 weeks with current streak, longest streak and total contributions.")]
    out += shell(W, H, "EQUALIZER · 26 WEEKS")
    out += bars(d["weeks"][-26:], 28, 190, 500, 130, "#8FB4E8", accent=BLUE, accent_n=3)
    def stat(y, label, value):
        out.append(f'<text x="580" y="{y}" font-size="9" letter-spacing="2" fill="{MUTED}">{label}</text>')
        out.append(f'<text x="580" y="{y+26}" font-size="24" font-weight="700" fill="{INK}">{escape(str(value))}</text>')
    if d["pending"]:
        cur = lon = tot = "--"
    else:
        cur, lon, tot = f'{d["current"]} days', f'{d["longest"]} days', f'{d["total"]:,}'
    stat(58, "ON REPEAT · CURRENT STREAK", cur)
    stat(106, "LONGEST PLAY · BEST STREAK", lon)
    stat(154, "PLAYS THIS YEAR", tot)
    out.append('</svg>')
    return "\n".join(out)


RENDERERS = {
    "mixtape-header.svg": render_header,
    "liner-notes.svg": render_liner,
    "side-b-tracks.svg": render_side_b,
    "genres.svg": render_genres,
    "equalizer.svg": render_equalizer,
}


def main():
    try:
        data = collect()
    except Exception as err:  # keep the previous SVGs if the API is unavailable
        print(f"mixtape: could not read GitHub API ({err}); leaving assets unchanged", file=sys.stderr)
        sys.exit(1)
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, fn in RENDERERS.items():
        (ASSETS / name).write_text(fn(data), encoding="utf-8")
    print(f"mixtape: {len(data['tracks'])} tracks, {data['total']} contributions "
          f"({data['source']}), streak {data['current']}/{data['longest']}")


if __name__ == "__main__":
    main()
