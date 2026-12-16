#!/usr/bin/env python3
"""Generate the original SVG illustrations and icons used by the v2 site.

Everything is vector and local.  The palette is borrowed from the visual
references in the local profile: warm paper, teal, rose, amber, slate.
"""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "img" / "art"
ICONS = ART / "icons"

PAPER = "#F7F2E8"
CREAM = "#FBF7EE"
INK = "#14322A"
SOFT = "#455054"
TEAL = "#308695"
ROSE = "#D45769"
AMBER = "#E69D45"
SAND = "#D4CFC9"
MUTED = "#6B7A75"


def save(name: str, body: str, *, icon: bool = False) -> None:
    target = (ICONS if icon else ART) / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body.strip() + "\n", encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ illustrations

HERO_ORBIT = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 520" role="img" aria-labelledby="title desc">
  <title id="title">Orbit of light</title>
  <desc id="desc">Fine concentric arcs and points of light circle a small iris.</desc>
  <defs>
    <radialGradient id="core" cx="50%" cy="48%" r="62%">
      <stop offset="0" stop-color="{CREAM}"/>
      <stop offset="0.78" stop-color="{PAPER}"/>
      <stop offset="1" stop-color="{PAPER}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{TEAL}"/>
      <stop offset="0.55" stop-color="{SOFT}"/>
      <stop offset="1" stop-color="{AMBER}"/>
    </linearGradient>
  </defs>
  <circle cx="260" cy="260" r="238" fill="url(#core)"/>
  <g fill="none" stroke-linecap="round">
    <circle cx="260" cy="260" r="214" stroke="{SAND}" stroke-width="1"/>
    <circle cx="260" cy="260" r="176" stroke="{TEAL}" stroke-width="1.2" stroke-opacity=".55" stroke-dasharray="1 9"/>
    <circle cx="260" cy="260" r="142" stroke="{SOFT}" stroke-width="1" stroke-opacity=".38"/>
    <path d="M66 300 C 120 170, 206 95, 342 72" stroke="url(#ring)" stroke-width="2.4" stroke-opacity=".8"/>
    <path d="M454 212 C 430 330, 348 424, 204 456" stroke="{ROSE}" stroke-width="1.4" stroke-opacity=".5"/>
    <path d="M130 428 C 202 476, 320 480, 430 410" stroke="{TEAL}" stroke-width="1" stroke-opacity=".4"/>
    <path d="M352 58 C 414 98, 456 158, 474 222" stroke="{AMBER}" stroke-width="2" stroke-opacity=".7"/>
  </g>
  <circle cx="260" cy="260" r="108" fill="{CREAM}" stroke="{SAND}" stroke-width="1"/>
  <circle cx="260" cy="260" r="92" fill="none" stroke="{SOFT}" stroke-width="1.2" stroke-opacity=".55"/>
  <circle cx="260" cy="260" r="72" fill="{TEAL}" fill-opacity=".12" stroke="{TEAL}" stroke-width="1.2" stroke-opacity=".7"/>
  <circle cx="260" cy="260" r="38" fill="{SOFT}"/>
  <circle cx="248" cy="246" r="13" fill="{CREAM}" fill-opacity=".83"/>
  <g fill="none" stroke="{SOFT}" stroke-width="1.1" stroke-opacity=".45">
    <path d="M260 166 V132"/><path d="M260 388 V354"/><path d="M166 260 H132"/><path d="M388 260 H354"/>
    <path d="M193 193 169 169"/><path d="M327 327 351 351"/><path d="M327 193 351 169"/><path d="M193 327 169 351"/>
  </g>
  <g>
    <circle cx="342" cy="72" r="5" fill="{AMBER}"/>
    <circle cx="454" cy="212" r="3.5" fill="{ROSE}"/>
    <circle cx="204" cy="456" r="4" fill="{TEAL}"/>
    <circle cx="66" cy="300" r="3" fill="{SOFT}"/>
    <circle cx="474" cy="222" r="2.5" fill="{AMBER}"/>
    <circle cx="130" cy="190" r="2.3" fill="{SOFT}" fill-opacity=".75"/>
    <circle cx="390" cy="405" r="2.6" fill="{AMBER}" fill-opacity=".85"/>
  </g>
</svg>
"""

WELLNESS_HERO = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 560" role="img" aria-labelledby="title desc">
  <title id="title">An eye holding a rising sun</title>
  <desc id="desc">An eye shape encloses a teal iris and a warm sun; soft rays and dots surround it.</desc>
  <rect width="760" height="560" rx="28" fill="{PAPER}"/>
  <g fill="none" stroke-linecap="round">
    <path d="M64 280 C 196 116, 564 116, 696 280 C 564 444, 196 444, 64 280 Z" fill="{CREAM}" stroke="{INK}" stroke-width="2"/>
    <path d="M118 280 C 228 170, 532 170, 642 280 C 532 390, 228 390, 118 280 Z" stroke="{SAND}" stroke-width="1.2" stroke-dasharray="1 8"/>
    <circle cx="380" cy="280" r="118" fill="{TEAL}" fill-opacity=".84"/>
    <circle cx="380" cy="280" r="92" fill="none" stroke="{CREAM}" stroke-opacity=".25" stroke-width="1"/>
    <circle cx="380" cy="280" r="46" fill="{AMBER}"/>
    <circle cx="380" cy="280" r="24" fill="{CREAM}" fill-opacity=".28"/>
  </g>
  <g stroke="{AMBER}" stroke-width="3" stroke-linecap="round" fill="none">
    <path d="M380 128 V92"/><path d="M380 432 V468"/><path d="M228 280 H192"/><path d="M532 280 H568"/>
    <path d="M272 172 248 148"/><path d="M488 388 512 412"/><path d="M488 172 512 148"/><path d="M272 388 248 412"/>
  </g>
  <g fill="none" stroke="{TEAL}" stroke-width="1.5" stroke-opacity=".55">
    <path d="M62 440 C 166 392, 240 454, 334 424 S 510 374, 698 438"/>
    <path d="M62 464 C 186 420, 260 478, 380 450 S 566 408, 698 462" stroke-opacity=".32"/>
  </g>
  <g>
    <circle cx="120" cy="138" r="5" fill="{ROSE}" fill-opacity=".75"/>
    <circle cx="662" cy="160" r="4" fill="{TEAL}" fill-opacity=".65"/>
    <circle cx="600" cy="462" r="5" fill="{AMBER}" fill-opacity=".8"/>
    <circle cx="154" cy="444" r="3" fill="{SOFT}" fill-opacity=".65"/>
    <circle cx="668" cy="342" r="3" fill="{ROSE}" fill-opacity=".55"/>
  </g>
</svg>
"""

WELLNESS_LIGHT = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 320" role="img" aria-labelledby="title desc">
  <title id="title">Light falling into focus</title>
  <desc id="desc">Warm rays pass through a lens and come together at a single point.</desc>
  <rect width="440" height="320" rx="20" fill="{PAPER}"/>
  <circle cx="86" cy="84" r="38" fill="{AMBER}"/>
  <g stroke="{AMBER}" stroke-width="3" stroke-linecap="round" fill="none">
    <path d="M86 24 V10"/><path d="M86 158 V144"/><path d="M26 84 H12"/><path d="M160 84 H146"/>
    <path d="M44 42 34 32"/><path d="M138 136 128 126"/><path d="M138 32 128 42"/><path d="M44 126 34 136"/>
  </g>
  <g stroke="{AMBER}" stroke-width="2" stroke-opacity=".5" fill="none">
    <path d="M112 68 246 152"/><path d="M114 94 246 158"/><path d="M116 118 246 164"/>
  </g>
  <path d="M236 112 C 262 66, 300 66, 322 112 C 300 160, 262 160, 236 112 Z" fill="{CREAM}" stroke="{TEAL}" stroke-width="2"/>
  <g stroke="{TEAL}" stroke-width="2" stroke-linecap="round" fill="none">
    <path d="M322 112 392 176"/><path d="M326 100 394 168"/><path d="M318 124 390 184"/>
  </g>
  <circle cx="394" cy="176" r="6" fill="{ROSE}"/>
  <g fill="none" stroke="{SOFT}" stroke-width="1" stroke-opacity=".35">
    <path d="M44 246 H396"/><path d="M44 262 H396" stroke-dasharray="2 9"/>
  </g>
  <circle cx="344" cy="64" r="5" fill="{ROSE}" fill-opacity=".8"/>
  <circle cx="368" cy="238" r="4" fill="{TEAL}" fill-opacity=".8"/>
</svg>
"""

WELLNESS_QUIET = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 320" role="img" aria-labelledby="title desc">
  <title id="title">Quiet rings</title>
  <desc id="desc">Soft concentric rings open around a dark center, like a quiet optic nerve.</desc>
  <rect width="440" height="320" rx="20" fill="{PAPER}"/>
  <circle cx="220" cy="160" r="124" fill="{CREAM}" stroke="{SAND}" stroke-width="1"/>
  <g fill="none">
    <circle cx="220" cy="160" r="102" stroke="{TEAL}" stroke-width="2" stroke-opacity=".6"/>
    <circle cx="220" cy="160" r="78" stroke="{SOFT}" stroke-width="1.4" stroke-opacity=".5"/>
    <circle cx="220" cy="160" r="54" stroke="{ROSE}" stroke-width="2" stroke-opacity=".55"/>
    <circle cx="220" cy="160" r="30" fill="{SOFT}"/>
    <circle cx="211" cy="150" r="8" fill="{CREAM}" fill-opacity=".7"/>
  </g>
  <g fill="none" stroke-linecap="round">
    <path d="M44 160 C 96 128, 130 126, 164 142" stroke="{TEAL}" stroke-width="2" stroke-opacity=".55"/>
    <path d="M396 160 C 344 192, 310 194, 276 178" stroke="{AMBER}" stroke-width="2" stroke-opacity=".75"/>
    <path d="M60 240 C 128 218, 180 224, 228 248" stroke="{ROSE}" stroke-width="1.4" stroke-opacity=".35"/>
  </g>
  <circle cx="70" cy="64" r="4" fill="{AMBER}" fill-opacity=".8"/>
  <circle cx="382" cy="72" r="3" fill="{TEAL}" fill-opacity=".6"/>
  <circle cx="376" cy="258" r="4" fill="{ROSE}" fill-opacity=".6"/>
</svg>
"""

WELLNESS_LIFE = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 320" role="img" aria-labelledby="title desc">
  <title id="title">A whole life in one line</title>
  <desc id="desc">A rising curving line passes through three bright circles, suggesting years and stages of life.</desc>
  <rect width="440" height="320" rx="20" fill="{PAPER}"/>
  <path d="M36 254 C 104 252, 114 178, 184 178 S 260 236, 316 164 S 388 74, 410 70" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>
  <path d="M36 274 C 120 272, 150 210, 220 210 S 300 260, 360 206 S 400 138, 414 128" fill="none" stroke="{AMBER}" stroke-width="1.4" stroke-opacity=".7" stroke-dasharray="2 9"/>
  <circle cx="108" cy="214" r="18" fill="{ROSE}" fill-opacity=".85"/>
  <circle cx="232" cy="190" r="26" fill="{TEAL}" fill-opacity=".85"/>
  <circle cx="348" cy="120" r="34" fill="{AMBER}"/>
  <circle cx="347" cy="108" r="10" fill="{CREAM}" fill-opacity=".65"/>
  <g fill="none" stroke="{SOFT}" stroke-width="1" stroke-opacity=".3">
    <path d="M40 270 H404"/><path d="M40 282 H404" stroke-dasharray="1 10"/>
  </g>
  <circle cx="384" cy="236" r="5" fill="{SOFT}" fill-opacity=".55"/>
  <circle cx="64" cy="96" r="4" fill="{TEAL}" fill-opacity=".6"/>
</svg>
"""

WELLNESS_CARE = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 320" role="img" aria-labelledby="title desc">
  <title id="title">A bridge from discovery to care</title>
  <desc id="desc">A light bridge arches over water, linking a small eye on one bank to a hand on the other.</desc>
  <rect width="440" height="320" rx="20" fill="{PAPER}"/>
  <g fill="none" stroke-linecap="round">
    <path d="M44 226 C 128 178, 312 178, 396 226" stroke="{TEAL}" stroke-width="3"/>
    <path d="M44 226 H396" stroke="{SOFT}" stroke-width="1.4" stroke-opacity=".5"/>
    <path d="M86 226 V254 M128 226 V268 M172 226 V276 M220 226 V279 M268 226 V276 M312 226 V268 M354 226 V254" stroke="{SOFT}" stroke-width="1" stroke-opacity=".4"/>
    <path d="M44 252 C 124 248, 180 266, 244 262 S 336 248, 396 254" stroke="{TEAL}" stroke-width="1" stroke-opacity=".35"/>
    <path d="M44 266 C 148 262, 206 284, 286 276 S 358 264, 396 268" stroke="{AMBER}" stroke-width="1" stroke-opacity=".55"/>
    <path d="M70 128 C 98 98, 134 98, 162 128 C 134 158, 98 158, 70 128 Z" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>
    <circle cx="116" cy="128" r="15" fill="{TEAL}" fill-opacity=".9"/>
    <circle cx="116" cy="128" r="6" fill="{CREAM}" fill-opacity=".7"/>
    <path d="M316 104 C 334 92, 358 94, 370 110 L 388 114 C 400 118, 398 132, 386 132 H 348 L 332 146 C 320 158, 302 148, 306 134 L 312 122" fill="{CREAM}" stroke="{AMBER}" stroke-width="1.6"/>
  </g>
  <circle cx="214" cy="86" r="24" fill="{AMBER}" fill-opacity=".88"/>
  <circle cx="294" cy="70" r="4" fill="{ROSE}" fill-opacity=".7"/>
  <circle cx="74" cy="74" r="3" fill="{TEAL}" fill-opacity=".6"/>
</svg>
"""

RESEARCH_LOOP = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 360" role="img" aria-labelledby="title desc">
  <title id="title">A loop, not a line</title>
  <desc id="desc">Four labelled points of a research loop — listen, read, test, translate — are joined by a circle.</desc>
  <rect width="520" height="360" rx="24" fill="{PAPER}"/>
  <g fill="none" stroke-linecap="round">
    <circle cx="260" cy="180" r="112" stroke="{SAND}" stroke-width="2"/>
    <path d="M346 80 A112 112 0 0 1 364 238" stroke="{TEAL}" stroke-width="4"/>
    <path d="M174 280 A112 112 0 0 1 156 122" stroke="{AMBER}" stroke-width="4"/>
    <path d="M260 68 A112 112 0 0 1 304 76" stroke="{ROSE}" stroke-width="4"/>
    <path d="M260 292 A112 112 0 0 1 216 284" stroke="{SOFT}" stroke-width="4"/>
  </g>
  <g font-family="Georgia, 'Times New Roman', serif" text-anchor="middle" fill="{INK}">
    <circle cx="260" cy="68" r="30" fill="{CREAM}" stroke="{TEAL}" stroke-width="1.5"/>
    <text x="260" y="75" font-size="24">01</text>
    <circle cx="372" cy="180" r="30" fill="{CREAM}" stroke="{AMBER}" stroke-width="1.5"/>
    <text x="372" y="187" font-size="24">02</text>
    <circle cx="260" cy="292" r="30" fill="{CREAM}" stroke="{ROSE}" stroke-width="1.5"/>
    <text x="260" y="299" font-size="24">03</text>
    <circle cx="148" cy="180" r="30" fill="{CREAM}" stroke="{SOFT}" stroke-width="1.5"/>
    <text x="148" y="187" font-size="24">04</text>
  </g>
  <g font-family="Arial, Helvetica, sans-serif" text-anchor="middle" fill="{SOFT}">
    <text x="260" y="124" font-size="12" letter-spacing="2">LISTEN</text>
    <text x="422" y="184" font-size="12" letter-spacing="2">READ</text>
    <text x="260" y="342" font-size="12" letter-spacing="2">TEST</text>
    <text x="98" y="184" font-size="12" letter-spacing="2">TRANSLATE</text>
  </g>
</svg>
"""


# ------------------------------------------------------------------------ icons

ICON_PATHS = {
    "sun": """
      <circle cx="12" cy="12" r="4"/>
      <path d="M12 2v2M12 20v2M4.9 4.9 6.3 6.3M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1 6.3 17.7M17.7 6.3l1.4-1.4"/>
    """,
    "eye": """
      <path d="M2.5 12S5.8 5.5 12 5.5 21.5 12 21.5 12 18.2 18.5 12 18.5 2.5 12 2.5 12Z"/>
      <circle cx="12" cy="12" r="3"/>
    """,
    "heart": """
      <path d="M20.3 5.6a5 5 0 0 0-7.1 0L12 6.8l-1.2-1.2a5 5 0 0 0-7.1 7.1L12 21l8.3-8.3a5 5 0 0 0 0-7.1Z"/>
    """,
    "moon": """
      <path d="M20.2 15.2A8.5 8.5 0 0 1 8.8 3.8 8.5 8.5 0 1 0 20.2 15.2Z"/>
    """,
    "shield": """
      <path d="M12 2.5 4.5 5.5v6c0 4.7 3.2 8 7.5 10 4.3-2 7.5-5.3 7.5-10v-6L12 2.5Z"/>
      <path d="m8.5 12 2.4 2.4 4.6-5"/>
    """,
    "alert": """
      <path d="M12 3 2.8 19.5h18.4L12 3Z"/>
      <path d="M12 9v4.5M12 17v.1"/>
    """,
    "care": """
      <path d="M12 20.5s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10.5c0 5.5-7 10-7 10Z"/>
      <path d="M5.5 12h3l1.5-2.2 2 4.4 1.6-2.2H18"/>
    """,
    "lens": """
      <circle cx="12" cy="12" r="7.5"/>
      <circle cx="12" cy="12" r="3"/>
      <path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22"/>
    """,
    "bridge": """
      <path d="M3 19h18M4 19c0-6 3.6-10 8-10s8 4 8 10"/>
      <path d="M8 19v-5M16 19v-5M4 19v-3M20 19v-3"/>
      <path d="M12 9V6.5"/>
    """,
    "spark": """
      <path d="m12 2.8 1.7 5.3 5.3 1.7-5.3 1.7-1.7 5.3-1.7-5.3-5.3-1.7 5.3-1.7L12 2.8Z"/>
      <path d="m19 16 .7 2.1 2.1.7-2.1.7L19 21.6l-.7-2.1-2.1-.7 2.1-.7L19 16Z"/>
    """,
}


def make_icons() -> None:
    for name, paths in ICON_PATHS.items():
        save(
            f"{name}.svg",
            f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>""",
            icon=True,
        )


def main() -> None:
    save("hero-orbit.svg", HERO_ORBIT)
    save("wellness-hero.svg", WELLNESS_HERO)
    save("wellness-light.svg", WELLNESS_LIGHT)
    save("wellness-quiet.svg", WELLNESS_QUIET)
    save("wellness-life.svg", WELLNESS_LIFE)
    save("wellness-care.svg", WELLNESS_CARE)
    save("research-loop.svg", RESEARCH_LOOP)
    make_icons()
    print("Wrote v2 SVG illustrations and icons.")


if __name__ == "__main__":
    main()
