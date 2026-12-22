"""Draws assets/games.svg from the live Roblox numbers on kaisan.lol. Run by .github/workflows/games.yml."""
import base64, json, re, sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

ASSETS = Path(__file__).parent / "assets"


def get(url):
    with urlopen(Request(url, headers={"User-Agent": "kaisan-readme"}), timeout=30) as r:
        return r.read()


def clean(name, limit):
    """Drop [TAGS] and emoji the embedded fonts can't draw, then shorten."""
    name = re.sub(r"\[.*?\]", "", name).replace("’", "'")
    name = " ".join("".join(c for c in name if " " <= c < "\u0180").split())
    return name if len(name) <= limit else name[: limit - 1].rstrip() + "…"


def draw(games, thumb, today):
    main, *rest = [g for g in games if g["available"]]
    title = clean(main["name"], 28)
    size = min(46, 780 / len(title))
    fav = f" · {main['favorites']:,} favorites" if main.get("favorites") else ""
    others = "".join(
        f'<g transform="translate({40 + i * 387} 455)"><text class="s" font-size="34">{escape(clean(g["name"], 28))}</text>'
        f'<text class="s dim" font-size="32" y="40">{g["visits"]:,} visits</text></g>'
        for i, g in enumerate(rest[:3])
    )
    rain = "".join(
        f'<path d="M{(i * 211) % 1240} -70l-8 56" style="animation-delay:-{i * 0.37 % 3:.2f}s;animation-duration:{2.2 + i % 5 * 0.35:.2f}s"/>'
        for i in range(30)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 540" role="img" aria-labelledby="t"><title id="t">{escape(title)}: {main["visits"]:,} visits on Roblox</title>
<style>{(ASSETS / "fonts.css").read_text()}text{{fill:#f4f4f6}}.r{{font-family:R,sans-serif}}.s{{font-family:S,serif}}.dim{{fill:#b4b4bc}}
.rain path{{stroke:#7fb2e5;stroke-opacity:.28;stroke-width:2;animation:fall linear infinite}}@keyframes fall{{to{{transform:translate(-90px,630px)}}}}
@media (prefers-reduced-motion:reduce){{.rain{{display:none}}}}</style>
<defs><clipPath id="c"><rect width="1200" height="540" rx="28"/></clipPath><clipPath id="i"><rect x="40" y="40" width="600" height="338" rx="18"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="1200" height="540" fill="#0f141b"/><g class="rain">{rain}</g></g>
<image x="40" y="40" width="600" height="338" preserveAspectRatio="xMidYMid slice" clip-path="url(#i)" href="data:image/webp;base64,{base64.b64encode(thumb).decode()}"/>
<text class="r" x="680" y="92" font-size="{size:.1f}">{escape(title)}</text>
<text class="r" x="674" y="236" font-size="136">{main["visits"]:,}</text>
<text class="s" x="680" y="298" font-size="42">visits{fav}</text>
<text class="s dim" x="680" y="366" font-size="32">Counted {today}</text>
{others}</svg>
"""


def check():
    g = {"name": "[NEW] A & <B> ❄️", "visits": 1234, "favorites": None, "available": True}
    svg = draw([{**g, "name": "gone", "available": False}, g, g], b"x", "1 Jan 2027")
    assert "A &amp; &lt;B&gt;<" in svg and "1,234" in svg and "gone" not in svg
    assert clean("x" * 40, 26) == "x" * 25 + "…"


if __name__ == "__main__":
    check()
    if "--check" not in sys.argv:
        games = json.loads(get("https://kaisan.lol/api/roblox"))["games"]
        first = next(g for g in games if g["available"])
        thumb = get(first["thumbnail"].replace("/Png/", "/Webp/"))
        today = datetime.now(timezone.utc).strftime("%-d %b %Y")
        (ASSETS / "games.svg").write_text(draw(games, thumb, today))
