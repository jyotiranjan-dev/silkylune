"""Bespoke animated visual scenes and emblems for each Silkylune theme.

Every theme uses a distinct composition, motion language, and symbolic emblem.
All decorative markup is marked aria-hidden='true' and respects prefers-reduced-motion.
"""

from __future__ import annotations


def render_theme_scene(theme_id: str, variant: str = "full") -> str:
    """Return unique animated scene HTML for a theme ('full', 'preview', or 'thumb')."""
    cls = f"t-scene t-scene--{variant} t-scene-{theme_id}"

    if theme_id == "midnight-galaxy":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-starfield fx-starfield--deep"></span>
          <span class="fx-starfield fx-starfield--near"></span>
          <svg class="fx-orbit-svg" viewBox="0 0 600 600" fill="none" preserveAspectRatio="xMidYMid slice">
            <ellipse cx="300" cy="300" rx="230" ry="74" transform="rotate(-18 300 300)" stroke="currentColor" stroke-opacity="0.22" stroke-width="1"/>
            <ellipse cx="300" cy="300" rx="168" ry="52" transform="rotate(14 300 300)" stroke="currentColor" stroke-opacity="0.16" stroke-width="1" stroke-dasharray="4 6"/>
            <g class="fx-orbit-dot-group">
              <circle cx="520" cy="242" r="4" fill="#D6B779"/>
            </g>
          </svg>
          <span class="fx-shooting-star"></span>
        </div>
        """

    if theme_id == "lunar-dream":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-moon-orb"></span>
          <span class="fx-moon-ring fx-moon-ring--1"></span>
          <span class="fx-moon-ring fx-moon-ring--2"></span>
          <span class="fx-mist fx-mist--a"></span>
          <span class="fx-mist fx-mist--b"></span>
          <svg class="fx-constellation" viewBox="0 0 400 220" fill="none" preserveAspectRatio="xMidYMid slice">
            <path d="M40 60 L108 38 L156 82 L222 50 L276 92 L344 58" stroke="currentColor" stroke-opacity="0.2" stroke-width="0.9"/>
            <circle cx="40" cy="60" r="2.2" fill="currentColor" fill-opacity="0.7"/>
            <circle cx="108" cy="38" r="1.8" fill="currentColor" fill-opacity="0.6"/>
            <circle cx="156" cy="82" r="2.5" fill="currentColor" fill-opacity="0.75"/>
            <circle cx="222" cy="50" r="2" fill="currentColor" fill-opacity="0.65"/>
            <circle cx="276" cy="92" r="1.8" fill="currentColor" fill-opacity="0.6"/>
            <circle cx="344" cy="58" r="2.4" fill="currentColor" fill-opacity="0.75"/>
          </svg>
        </div>
        """

    if theme_id == "golden-celebration":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <svg class="fx-deco-burst" viewBox="0 0 600 600" fill="none">
            <g class="fx-deco-spin" stroke="#D6B779" stroke-opacity="0.22" stroke-width="0.9">
              <line x1="300" y1="20" x2="300" y2="580"/>
              <line x1="20" y1="300" x2="580" y2="300"/>
              <line x1="102" y1="102" x2="498" y2="498"/>
              <line x1="498" y1="102" x2="102" y2="498"/>
              <line x1="300" y1="60" x2="300" y2="540" transform="rotate(22.5 300 300)"/>
              <line x1="300" y1="60" x2="300" y2="540" transform="rotate(67.5 300 300)"/>
              <line x1="300" y1="60" x2="300" y2="540" transform="rotate(112.5 300 300)"/>
              <line x1="300" y1="60" x2="300" y2="540" transform="rotate(157.5 300 300)"/>
            </g>
            <rect x="190" y="190" width="220" height="220" transform="rotate(45 300 300)" stroke="#D6B779" stroke-opacity="0.18" stroke-width="1"/>
          </svg>
          <span class="fx-gold-ember fx-e1"></span>
          <span class="fx-gold-ember fx-e2"></span>
          <span class="fx-gold-ember fx-e3"></span>
          <span class="fx-gold-ember fx-e4"></span>
          <span class="fx-gold-ember fx-e5"></span>
          <span class="fx-gold-ember fx-e6"></span>
        </div>
        """

    if theme_id == "romantic-glow":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-bokeh fx-b1"></span>
          <span class="fx-bokeh fx-b2"></span>
          <span class="fx-bokeh fx-b3"></span>
          <span class="fx-bokeh fx-b4"></span>
          <span class="fx-silk-sheen"></span>
        </div>
        """

    if theme_id == "minimal-elegance":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-arch-grid"></span>
          <span class="fx-gallery-sweep"></span>
          <span class="fx-corner-tick fx-ct-tl"></span>
          <span class="fx-corner-tick fx-ct-tr"></span>
          <span class="fx-corner-tick fx-ct-bl"></span>
          <span class="fx-corner-tick fx-ct-br"></span>
        </div>
        """

    if theme_id == "floral-dreams":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <svg class="fx-branch fx-branch--tl" viewBox="0 0 220 180" fill="none">
            <path d="M-8 14 C48 22, 92 54, 152 108" stroke="#9EB9A9" stroke-opacity="0.45" stroke-width="1.6" stroke-linecap="round"/>
            <path d="M52 28 C44 6, 70 2, 78 24 C66 36, 56 36, 52 28Z" fill="#E5B8BE" fill-opacity="0.34"/>
            <path d="M90 54 C96 28, 124 30, 120 56 C106 66, 94 64, 90 54Z" fill="#9EB9A9" fill-opacity="0.3"/>
            <path d="M62 46 C36 52, 34 80, 62 76 C70 64, 68 52, 62 46Z" fill="#9EB9A9" fill-opacity="0.28"/>
            <path d="M126 84 C122 60, 148 56, 152 82 C142 94, 130 92, 126 84Z" fill="#F2EBDD" fill-opacity="0.28"/>
            <circle cx="156" cy="111" r="5" fill="#E5B8BE" fill-opacity="0.55"/>
          </svg>
          <svg class="fx-branch fx-branch--br" viewBox="0 0 220 180" fill="none">
            <path d="M228 166 C172 158, 128 126, 68 72" stroke="#9EB9A9" stroke-opacity="0.45" stroke-width="1.6" stroke-linecap="round"/>
            <path d="M168 152 C176 174, 150 178, 142 156 C154 144, 164 144, 168 152Z" fill="#E5B8BE" fill-opacity="0.34"/>
            <path d="M130 126 C124 152, 96 150, 100 124 C114 114, 126 116, 130 126Z" fill="#9EB9A9" fill-opacity="0.3"/>
            <path d="M158 134 C184 128, 186 100, 158 104 C150 116, 152 128, 158 134Z" fill="#9EB9A9" fill-opacity="0.28"/>
            <circle cx="64" cy="69" r="5" fill="#E5B8BE" fill-opacity="0.55"/>
          </svg>
          <span class="fx-petal fx-p1"></span>
          <span class="fx-petal fx-p2"></span>
          <span class="fx-petal fx-p3"></span>
          <span class="fx-petal fx-p4"></span>
          <span class="fx-petal fx-p5"></span>
        </div>
        """

    if theme_id == "cinematic-night":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-cinema-beam"></span>
          <span class="fx-starfield fx-starfield--deep"></span>
          <svg class="fx-horizon-svg" viewBox="0 0 800 220" preserveAspectRatio="none" fill="none">
            <path d="M0 170 L95 128 L175 152 L285 104 L390 148 L505 92 L615 142 L720 112 L800 148 L800 220 L0 220 Z" fill="#060A15" fill-opacity="0.88"/>
            <path d="M0 184 L120 156 L230 176 L355 138 L475 170 L610 146 L735 172 L800 158 L800 220 L0 220 Z" fill="#04070F"/>
          </svg>
          <span class="fx-letterbox fx-letterbox--top"></span>
          <span class="fx-letterbox fx-letterbox--bottom"></span>
        </div>
        """

    if theme_id == "soft-pastel":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-cloud-blob fx-cb1"></span>
          <span class="fx-cloud-blob fx-cb2"></span>
          <span class="fx-cloud-blob fx-cb3"></span>
          <span class="fx-pastel-arch"></span>
          <span class="fx-pastel-dot fx-pd1"></span>
          <span class="fx-pastel-dot fx-pd2"></span>
          <span class="fx-pastel-dot fx-pd3"></span>
          <span class="fx-pastel-dot fx-pd4"></span>
        </div>
        """

    if theme_id == "aurora-borealis":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-starfield fx-starfield--deep"></span>
          <span class="fx-aurora fx-aurora--1"></span>
          <span class="fx-aurora fx-aurora--2"></span>
          <span class="fx-aurora fx-aurora--3"></span>
          <svg class="fx-pine-ridge" viewBox="0 0 800 160" preserveAspectRatio="none" fill="none">
            <path d="M0 160 L0 120 L22 100 L38 124 L56 90 L78 126 L98 104 L120 128 L148 82 L176 128 L208 108 L238 134 L272 96 L300 132 L338 112 L370 136 L408 88 L440 130 L478 102 L512 134 L548 92 L582 128 L618 106 L652 130 L688 86 L724 128 L758 104 L800 132 L800 160 Z" fill="#050B11"/>
          </svg>
        </div>
        """

    if theme_id == "paper-lanterns":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-lantern-glow-horizon"></span>
          <span class="fx-lantern fx-l1"></span>
          <span class="fx-lantern fx-l2"></span>
          <span class="fx-lantern fx-l3"></span>
          <span class="fx-lantern fx-l4"></span>
          <span class="fx-lantern fx-l5"></span>
          <span class="fx-lantern fx-l6"></span>
        </div>
        """

    if theme_id == "winter-snowfall":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-snow-glow"></span>
          <span class="fx-snow-layer fx-snow--far"></span>
          <span class="fx-snow-layer fx-snow--near"></span>
          <span class="fx-flake fx-f1"></span>
          <span class="fx-flake fx-f2"></span>
          <span class="fx-flake fx-f3"></span>
          <span class="fx-flake fx-f4"></span>
          <span class="fx-flake fx-f5"></span>
          <span class="fx-flake fx-f6"></span>
          <svg class="fx-alpine-ridge" viewBox="0 0 800 180" preserveAspectRatio="none" fill="none">
            <path d="M0 180 L0 132 L110 82 L195 124 L310 66 L435 120 L545 78 L660 128 L745 96 L800 118 L800 180 Z" fill="#0E1C2D" fill-opacity="0.72"/>
            <path d="M0 180 L0 148 L150 118 L275 150 L395 108 L520 146 L655 116 L800 144 L800 180 Z" fill="#07101A" fill-opacity="0.9"/>
          </svg>
        </div>
        """

    if theme_id == "emerald-velvet":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-velvet-glow fx-vg1"></span>
          <span class="fx-velvet-glow fx-vg2"></span>
          <svg class="fx-filigree" viewBox="0 0 600 600" fill="none" preserveAspectRatio="xMidYMid slice">
            <rect x="34" y="34" width="532" height="532" rx="4" stroke="#E2C281" stroke-opacity="0.24" stroke-width="1"/>
            <rect x="48" y="48" width="504" height="504" rx="2" stroke="#E2C281" stroke-opacity="0.14" stroke-width="1"/>
            <path d="M300 22 L308 34 L300 46 L292 34 Z" fill="#E2C281" fill-opacity="0.5"/>
            <path d="M300 554 L308 566 L300 578 L292 566 Z" fill="#E2C281" fill-opacity="0.5"/>
            <circle cx="34" cy="34" r="5" stroke="#E2C281" stroke-opacity="0.45" stroke-width="1"/>
            <circle cx="566" cy="34" r="5" stroke="#E2C281" stroke-opacity="0.45" stroke-width="1"/>
            <circle cx="34" cy="566" r="5" stroke="#E2C281" stroke-opacity="0.45" stroke-width="1"/>
            <circle cx="566" cy="566" r="5" stroke="#E2C281" stroke-opacity="0.45" stroke-width="1"/>
          </svg>
          <span class="fx-brass-glint fx-bg1"></span>
          <span class="fx-brass-glint fx-bg2"></span>
          <span class="fx-brass-glint fx-bg3"></span>
        </div>
        """

    if theme_id == "champagne-sparkle":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-champagne-sheen"></span>
          <span class="fx-bubble fx-bu1"></span>
          <span class="fx-bubble fx-bu2"></span>
          <span class="fx-bubble fx-bu3"></span>
          <span class="fx-bubble fx-bu4"></span>
          <span class="fx-bubble fx-bu5"></span>
          <span class="fx-bubble fx-bu6"></span>
          <span class="fx-bubble fx-bu7"></span>
          <span class="fx-bubble fx-bu8"></span>
          <span class="fx-glint-star fx-gs1"></span>
          <span class="fx-glint-star fx-gs2"></span>
          <span class="fx-glint-star fx-gs3"></span>
        </div>
        """

    if theme_id == "cherry-blossom":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-sakura-sun"></span>
          <svg class="fx-sakura-branch" viewBox="0 0 320 200" fill="none">
            <path d="M-10 18 C52 28, 118 46, 198 106 C234 132, 262 142, 294 148" stroke="#5A3342" stroke-opacity="0.58" stroke-width="3" stroke-linecap="round"/>
            <path d="M98 44 C126 30, 148 26, 174 20" stroke="#5A3342" stroke-opacity="0.48" stroke-width="1.8" stroke-linecap="round"/>
            <path d="M168 84 C194 74, 214 66, 236 52" stroke="#5A3342" stroke-opacity="0.45" stroke-width="1.6" stroke-linecap="round"/>
            <g fill="#F0B0C6" fill-opacity="0.88">
              <circle cx="88" cy="36" r="8"/><circle cx="100" cy="40" r="7"/><circle cx="93" cy="49" r="7"/>
              <circle cx="174" cy="20" r="9"/><circle cx="164" cy="26" r="7"/><circle cx="182" cy="28" r="6"/>
              <circle cx="200" cy="108" r="8"/><circle cx="212" cy="102" r="7"/><circle cx="208" cy="116" r="6"/>
              <circle cx="238" cy="52" r="8"/><circle cx="248" cy="58" r="6"/>
              <circle cx="292" cy="148" r="7"/>
            </g>
            <g fill="#B84D70" fill-opacity="0.65">
              <circle cx="94" cy="42" r="2.2"/><circle cx="173" cy="24" r="2.4"/><circle cx="207" cy="108" r="2.2"/><circle cx="242" cy="55" r="2"/>
            </g>
          </svg>
          <span class="fx-sakura-petal fx-sp1"></span>
          <span class="fx-sakura-petal fx-sp2"></span>
          <span class="fx-sakura-petal fx-sp3"></span>
          <span class="fx-sakura-petal fx-sp4"></span>
          <span class="fx-sakura-petal fx-sp5"></span>
          <span class="fx-sakura-petal fx-sp6"></span>
        </div>
        """

    if theme_id == "sunset-horizon":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-sunset-sun"></span>
          <span class="fx-sunset-haze"></span>
          <div class="fx-water-band">
            <span class="fx-water-glint fx-wg1"></span>
            <span class="fx-water-glint fx-wg2"></span>
            <span class="fx-water-glint fx-wg3"></span>
            <span class="fx-water-glint fx-wg4"></span>
          </div>
        </div>
        """

    if theme_id == "ivory-calligraphy":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-paper-grain"></span>
          <span class="fx-window-shadow"></span>
          <span class="fx-engraved-border"></span>
        </div>
        """

    if theme_id == "sapphire-starlight":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-starfield fx-starfield--deep"></span>
          <svg class="fx-astrolabe-svg" viewBox="0 0 600 600" fill="none">
            <g class="fx-astro-outer" stroke="#E5CA8C" stroke-opacity="0.24" stroke-width="1">
              <circle cx="300" cy="300" r="240"/>
              <circle cx="300" cy="300" r="228" stroke-dasharray="2 10"/>
              <line x1="300" y1="42" x2="300" y2="74"/><line x1="300" y1="526" x2="300" y2="558"/>
              <line x1="42" y1="300" x2="74" y2="300"/><line x1="526" y1="300" x2="558" y2="300"/>
            </g>
            <g class="fx-astro-inner" stroke="#CFD9F0" stroke-opacity="0.20" stroke-width="0.9">
              <circle cx="300" cy="300" r="168"/>
              <circle cx="300" cy="242" r="110" stroke-dasharray="5 7"/>
              <circle cx="300" cy="300" r="4" fill="#E5CA8C" fill-opacity="0.8"/>
            </g>
          </svg>
          <span class="fx-diamond-star fx-ds1"></span>
          <span class="fx-diamond-star fx-ds2"></span>
          <span class="fx-diamond-star fx-ds3"></span>
          <span class="fx-diamond-star fx-ds4"></span>
        </div>
        """

    if theme_id == "bioluminescent-tide":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-tide-glow"></span>
          <span class="fx-bio-speck fx-bs1"></span>
          <span class="fx-bio-speck fx-bs2"></span>
          <span class="fx-bio-speck fx-bs3"></span>
          <span class="fx-bio-speck fx-bs4"></span>
          <span class="fx-bio-speck fx-bs5"></span>
          <span class="fx-bio-speck fx-bs6"></span>
          <svg class="fx-wave-svg fx-wave--back" viewBox="0 0 1200 180" preserveAspectRatio="none" fill="none">
            <path d="M0 90 Q150 40 300 90 T600 90 T900 90 T1200 90 V180 H0 Z" fill="#0A3A47" fill-opacity="0.58"/>
            <path d="M0 90 Q150 40 300 90 T600 90 T900 90 T1200 90" stroke="#6EE2E6" stroke-opacity="0.45" stroke-width="2"/>
          </svg>
          <svg class="fx-wave-svg fx-wave--front" viewBox="0 0 1200 180" preserveAspectRatio="none" fill="none">
            <path d="M0 116 Q180 72 360 116 T720 116 T1080 116 T1440 116 V180 H0 Z" fill="#051B24" fill-opacity="0.88"/>
            <path d="M0 116 Q180 72 360 116 T720 116 T1080 116 T1440 116" stroke="#8CF2F5" stroke-opacity="0.32" stroke-width="1.4"/>
          </svg>
        </div>
        """

    if theme_id == "crimson-gala":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-curtain fx-curtain--left"></span>
          <span class="fx-curtain fx-curtain--right"></span>
          <span class="fx-gala-spot"></span>
          <span class="fx-gala-dust fx-gd1"></span>
          <span class="fx-gala-dust fx-gd2"></span>
          <span class="fx-gala-dust fx-gd3"></span>
          <span class="fx-gala-dust fx-gd4"></span>
          <span class="fx-gala-dust fx-gd5"></span>
        </div>
        """

    if theme_id == "starburst-fireworks":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-starfield fx-starfield--deep"></span>
          <svg class="fx-fw fx-fw--1" viewBox="0 0 180 180" fill="none">
            <g stroke="#F2CB88" stroke-width="1.6" stroke-linecap="round">
              <line x1="90" y1="22" x2="90" y2="54"/><line x1="90" y1="126" x2="90" y2="158"/>
              <line x1="22" y1="90" x2="54" y2="90"/><line x1="126" y1="90" x2="158" y2="90"/>
              <line x1="42" y1="42" x2="64" y2="64"/><line x1="116" y1="116" x2="138" y2="138"/>
              <line x1="138" y1="42" x2="116" y2="64"/><line x1="64" y1="116" x2="42" y2="138"/>
            </g>
            <circle cx="90" cy="90" r="3" fill="#FFF3D2"/>
          </svg>
          <svg class="fx-fw fx-fw--2" viewBox="0 0 180 180" fill="none">
            <g stroke="#F0A59B" stroke-width="1.4" stroke-linecap="round">
              <line x1="90" y1="26" x2="90" y2="58"/><line x1="90" y1="122" x2="90" y2="154"/>
              <line x1="26" y1="90" x2="58" y2="90"/><line x1="122" y1="90" x2="154" y2="90"/>
              <line x1="45" y1="45" x2="67" y2="67"/><line x1="113" y1="113" x2="135" y2="135"/>
              <line x1="135" y1="45" x2="113" y2="67"/><line x1="67" y1="113" x2="45" y2="135"/>
            </g>
            <circle cx="90" cy="90" r="2.5" fill="#FFE6E1"/>
          </svg>
          <svg class="fx-fw fx-fw--3" viewBox="0 0 180 180" fill="none">
            <g stroke="#C7D7F5" stroke-width="1.3" stroke-linecap="round">
              <line x1="90" y1="30" x2="90" y2="60"/><line x1="90" y1="120" x2="90" y2="150"/>
              <line x1="30" y1="90" x2="60" y2="90"/><line x1="120" y1="90" x2="150" y2="90"/>
              <line x1="48" y1="48" x2="68" y2="68"/><line x1="112" y1="112" x2="132" y2="132"/>
              <line x1="132" y1="48" x2="112" y2="68"/><line x1="68" y1="112" x2="48" y2="132"/>
            </g>
            <circle cx="90" cy="90" r="2.5" fill="#FFFFFF"/>
          </svg>
          <svg class="fx-skyline" viewBox="0 0 800 120" preserveAspectRatio="none" fill="none">
            <path d="M0 120 V86 H44 V60 H72 V86 H112 V42 H148 V86 H190 V68 H240 V92 H288 V48 H318 V32 H346 V48 H372 V88 H428 V58 H472 V86 H520 V40 H560 V86 H610 V66 H666 V90 H710 V52 H752 V86 H800 V120 Z" fill="#050812"/>
          </svg>
        </div>
        """

    if theme_id == "lotus-pond":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-pond-glow"></span>
          <span class="fx-ripple fx-rp1"></span>
          <span class="fx-ripple fx-rp2"></span>
          <span class="fx-ripple fx-rp3"></span>
          <svg class="fx-lily-pad fx-lp--l" viewBox="0 0 120 80" fill="none">
            <path d="M60 40 L108 26 A52 34 0 1 0 112 48 Z" fill="#1C4640" fill-opacity="0.62" stroke="#538D84" stroke-opacity="0.3"/>
          </svg>
          <svg class="fx-lily-pad fx-lp--r" viewBox="0 0 120 80" fill="none">
            <path d="M60 40 L16 28 A48 30 0 1 1 14 48 Z" fill="#173A35" fill-opacity="0.58" stroke="#F2BAC4" stroke-opacity="0.22"/>
            <ellipse cx="64" cy="36" rx="10" ry="6" fill="#F2BAC4" fill-opacity="0.62"/>
            <ellipse cx="56" cy="38" rx="8" ry="5" fill="#F9DCE2" fill-opacity="0.52"/>
          </svg>
        </div>
        """

    if theme_id == "amber-hearth":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-hearth-beam"></span>
          <span class="fx-hearth-pool"></span>
          <span class="fx-mote fx-m1"></span>
          <span class="fx-mote fx-m2"></span>
          <span class="fx-mote fx-m3"></span>
          <span class="fx-mote fx-m4"></span>
          <span class="fx-mote fx-m5"></span>
          <span class="fx-mote fx-m6"></span>
        </div>
        """

    if theme_id == "terracotta-sun":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-terra-sun"></span>
          <span class="fx-terra-beam"></span>
          <svg class="fx-terra-hills" viewBox="0 0 800 260" preserveAspectRatio="none" fill="none">
            <path d="M0 190 Q210 70 420 175 T800 140 V260 H0 Z" fill="#C97B63" fill-opacity="0.26"/>
            <path d="M0 218 Q180 128 380 202 T800 178 V260 H0 Z" fill="#B05B43" fill-opacity="0.32"/>
            <path d="M0 240 Q260 190 540 232 T800 214 V260 H0 Z" fill="#6B7E68" fill-opacity="0.22"/>
          </svg>
        </div>
        """

    if theme_id == "matcha-mist":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-zen-fog fx-zf1"></span>
          <span class="fx-zen-fog fx-zf2"></span>
          <svg class="fx-bamboo" viewBox="0 0 240 260" fill="none">
            <path d="M210 268 C196 196, 184 126, 174 28" stroke="#4D6E55" stroke-opacity="0.46" stroke-width="3" stroke-linecap="round"/>
            <path d="M188 144 C156 130, 128 134, 110 152 C140 158, 168 156, 188 144 Z" fill="#4D6E55" fill-opacity="0.36"/>
            <path d="M181 92 C148 74, 120 80, 102 98 C132 104, 162 102, 181 92 Z" fill="#6E8F74" fill-opacity="0.36"/>
            <path d="M176 58 C202 36, 224 38, 236 52 C216 62, 194 64, 176 58 Z" fill="#4D6E55" fill-opacity="0.32"/>
          </svg>
        </div>
        """

    if theme_id == "rose-quartz":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <span class="fx-quartz-facet fx-qf1"></span>
          <span class="fx-quartz-facet fx-qf2"></span>
          <span class="fx-quartz-facet fx-qf3"></span>
          <span class="fx-quartz-sheen"></span>
        </div>
        """

    if theme_id == "slate-monograph":
        return f"""
        <div class="{cls}" aria-hidden="true">
          <svg class="fx-topo-svg" viewBox="0 0 800 500" preserveAspectRatio="xMidYMid slice" fill="none">
            <g stroke="#93AFCB" stroke-opacity="0.22" stroke-width="1">
              <path d="M-40 340 C120 260, 260 400, 420 280 C560 170, 680 260, 860 180"/>
              <path d="M-40 375 C135 295, 275 435, 435 315 C575 205, 695 295, 860 215"/>
              <path d="M-40 410 C150 330, 290 470, 450 350 C590 240, 710 330, 860 250"/>
              <path d="M-40 140 C160 60, 320 180, 490 95 C630 25, 730 110, 860 55" stroke-opacity="0.14"/>
              <path d="M-40 175 C175 95, 335 215, 505 130 C645 60, 745 145, 860 90" stroke-opacity="0.14"/>
            </g>
          </svg>
          <span class="fx-mono-sweep"></span>
        </div>
        """

    return f'<div class="{cls}" aria-hidden="true"><span class="fx-starfield fx-starfield--deep"></span></div>'


def render_theme_emblem(theme_id: str) -> str:
    """Return a distinct symbolic SVG emblem for the recipient opening screen."""
    emblems = {
        "midnight-galaxy": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<ellipse cx="32" cy="32" rx="28" ry="10" transform="rotate(-22 32 32)" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.2"/>'
            '<path d="M36 16a16 16 0 1 0 9 27A13.5 13.5 0 0 1 36 16Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
            '<circle cx="48" cy="21" r="2.2" fill="#D6B779"/>'
            "</svg>"
        ),
        "lunar-dream": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<circle cx="32" cy="32" r="24" stroke="currentColor" stroke-opacity="0.3" stroke-width="1"/>'
            '<circle cx="32" cy="32" r="14" fill="currentColor" fill-opacity="0.88"/>'
            '<circle cx="27" cy="27" r="3" fill="#181B35" fill-opacity="0.16"/>'
            '<circle cx="37" cy="36" r="2" fill="#181B35" fill-opacity="0.14"/>'
            "</svg>"
        ),
        "golden-celebration": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M32 6 L36 28 L58 32 L36 36 L32 58 L28 36 L6 32 L28 28 Z" fill="currentColor" fill-opacity="0.9"/>'
            '<rect x="20" y="20" width="24" height="24" transform="rotate(45 32 32)" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.1"/>'
            "</svg>"
        ),
        "romantic-glow": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<circle cx="32" cy="32" r="23" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-opacity="0.5" stroke-width="1.2"/>'
            '<path d="M32 43s-11-7-11-14.5a6 6 0 0 1 11-3.4 6 6 0 0 1 11 3.4C43 36 32 43 32 43Z" fill="currentColor" fill-opacity="0.88"/>'
            "</svg>"
        ),
        "minimal-elegance": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<rect x="14" y="14" width="36" height="36" stroke="currentColor" stroke-opacity="0.65" stroke-width="1.2"/>'
            '<line x1="22" y1="32" x2="42" y2="32" stroke="currentColor" stroke-width="1.4"/>'
            '<circle cx="32" cy="32" r="2.5" fill="currentColor"/>'
            "</svg>"
        ),
        "floral-dreams": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M32 14 C38 22 38 30 32 34 C26 30 26 22 32 14Z" fill="currentColor" fill-opacity="0.88"/>'
            '<path d="M16 26 C24 22 30 26 32 34 C24 36 18 32 16 26Z" fill="currentColor" fill-opacity="0.62"/>'
            '<path d="M48 26 C40 22 34 26 32 34 C40 36 46 32 48 26Z" fill="currentColor" fill-opacity="0.62"/>'
            '<path d="M32 34 V52" stroke="#9EB9A9" stroke-width="1.6" stroke-linecap="round"/>'
            "</svg>"
        ),
        "cinematic-night": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<rect x="10" y="18" width="44" height="28" rx="3" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.2"/>'
            '<path d="M27 25 L41 32 L27 39 Z" fill="currentColor" fill-opacity="0.88"/>'
            "</svg>"
        ),
        "soft-pastel": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M16 48 V32 A16 16 0 0 1 48 32 V48 Z" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.4" fill="currentColor" fill-opacity="0.10"/>'
            '<circle cx="32" cy="30" r="6" fill="currentColor" fill-opacity="0.72"/>'
            "</svg>"
        ),
        "aurora-borealis": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M10 38 C20 20, 30 48, 42 24 C48 14, 52 24, 56 20" stroke="#7AE2C2" stroke-width="2.2" stroke-linecap="round"/>'
            '<path d="M12 45 C24 30, 34 52, 46 32 C50 24, 54 30, 56 28" stroke="#A99AE8" stroke-opacity="0.78" stroke-width="1.6" stroke-linecap="round"/>'
            '<circle cx="24" cy="16" r="1.8" fill="#E8FFF8"/>'
            '<circle cx="46" cy="14" r="1.5" fill="#E8FFF8"/>'
            "</svg>"
        ),
        "paper-lanterns": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M24 20 H40 L44 38 C44 43 38 46 32 46 C26 46 20 43 20 38 Z" fill="#F2B86B" fill-opacity="0.88" stroke="#FFE3B3" stroke-width="1.2"/>'
            '<ellipse cx="32" cy="40" rx="5" ry="3.5" fill="#FFF3D1"/>'
            '<line x1="32" y1="46" x2="32" y2="54" stroke="#E5A256" stroke-width="1.4" stroke-linecap="round"/>'
            "</svg>"
        ),
        "winter-snowfall": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<g stroke="currentColor" stroke-width="1.6" stroke-linecap="round">'
            '<line x1="32" y1="10" x2="32" y2="54"/>'
            '<line x1="13" y1="21" x2="51" y2="43"/>'
            '<line x1="13" y1="43" x2="51" y2="21"/>'
            '<path d="M27 15 L32 20 L37 15M27 49 L32 44 L37 49"/>'
            '<path d="M16 28 L22 26 L20 20M48 36 L42 38 L44 44"/>'
            '<path d="M16 36 L22 38 L20 44M48 28 L42 26 L44 20"/>'
            "</g>"
            '<circle cx="32" cy="32" r="3" fill="currentColor"/>'
            "</svg>"
        ),
        "emerald-velvet": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<polygon points="32,8 50,14 56,32 50,50 32,56 14,50 8,32 14,14" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.2"/>'
            '<path d="M32 15 L35.5 28.5 L49 32 L35.5 35.5 L32 49 L28.5 35.5 L15 32 L28.5 28.5 Z" fill="currentColor" fill-opacity="0.9"/>'
            '<circle cx="32" cy="32" r="2.6" fill="#071612"/>'
            "</svg>"
        ),
        "champagne-sparkle": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M24 14 L26.5 24.5 L37 27 L26.5 29.5 L24 40 L21.5 29.5 L11 27 L21.5 24.5 Z" fill="currentColor" fill-opacity="0.92"/>'
            '<path d="M44 28 L45.8 35.2 L53 37 L45.8 38.8 L44 46 L42.2 38.8 L35 37 L42.2 35.2 Z" fill="#F8DFC6" fill-opacity="0.88"/>'
            '<circle cx="42" cy="18" r="2.4" fill="currentColor" fill-opacity="0.72"/>'
            '<circle cx="19" cy="47" r="1.8" fill="#F8DFC6" fill-opacity="0.65"/>'
            "</svg>"
        ),
        "cherry-blossom": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<g fill="#E8A8BD" stroke="#B84D70" stroke-opacity="0.5" stroke-width="1">'
            '<ellipse cx="32" cy="19" rx="6.5" ry="10"/>'
            '<ellipse cx="44" cy="28" rx="6.5" ry="10" transform="rotate(72 44 28)"/>'
            '<ellipse cx="39" cy="42" rx="6.5" ry="10" transform="rotate(144 39 42)"/>'
            '<ellipse cx="25" cy="42" rx="6.5" ry="10" transform="rotate(216 25 42)"/>'
            '<ellipse cx="20" cy="28" rx="6.5" ry="10" transform="rotate(288 20 28)"/>'
            "</g>"
            '<circle cx="32" cy="32" r="4.5" fill="#B84D70"/>'
            '<circle cx="32" cy="32" r="2" fill="#FFF2F6"/>'
            "</svg>"
        ),
        "sunset-horizon": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M16 36 A16 16 0 0 1 48 36 Z" fill="currentColor" fill-opacity="0.9"/>'
            '<line x1="10" y1="38" x2="54" y2="38" stroke="#F0B7C5" stroke-width="1.6" stroke-linecap="round"/>'
            '<line x1="16" y1="44" x2="48" y2="44" stroke="currentColor" stroke-opacity="0.68" stroke-width="1.4" stroke-linecap="round"/>'
            '<line x1="23" y1="50" x2="41" y2="50" stroke="#F0B7C5" stroke-opacity="0.48" stroke-width="1.2" stroke-linecap="round"/>'
            "</svg>"
        ),
        "ivory-calligraphy": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<circle cx="32" cy="32" r="22" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.1"/>'
            '<circle cx="32" cy="32" r="18" stroke="currentColor" stroke-opacity="0.28" stroke-width="1"/>'
            '<path d="M32 20 L34.5 29.5 L44 32 L34.5 34.5 L32 44 L29.5 34.5 L20 32 L29.5 29.5 Z" fill="currentColor" fill-opacity="0.88"/>'
            "</svg>"
        ),
        "sapphire-starlight": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<circle cx="32" cy="32" r="22" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.2"/>'
            '<path d="M32 8 L35 27 L54 32 L35 37 L32 56 L29 37 L10 32 L29 27 Z" fill="currentColor" fill-opacity="0.9"/>'
            '<path d="M21 21 L32 29 L43 21 L35 32 L43 43 L32 35 L21 43 L29 32 Z" fill="#CFD9F0" fill-opacity="0.55"/>'
            "</svg>"
        ),
        "bioluminescent-tide": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M12 36 Q22 22 32 36 T52 36" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>'
            '<path d="M18 44 Q28 34 38 44 T50 42" stroke="currentColor" stroke-opacity="0.6" stroke-width="1.6" stroke-linecap="round"/>'
            '<path d="M32 14 C37 21 39 24 39 27 A7 7 0 0 1 25 27 C25 24 27 21 32 14 Z" fill="currentColor" fill-opacity="0.86"/>'
            "</svg>"
        ),
        "crimson-gala": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<rect x="15" y="15" width="34" height="34" rx="2" stroke="currentColor" stroke-opacity="0.5" stroke-width="1.1"/>'
            '<rect x="15" y="15" width="34" height="34" rx="2" transform="rotate(45 32 32)" stroke="currentColor" stroke-opacity="0.38" stroke-width="1"/>'
            '<path d="M32 17 L34.8 29.2 L47 32 L34.8 34.8 L32 47 L29.2 34.8 L17 32 L29.2 29.2 Z" fill="currentColor" fill-opacity="0.94"/>'
            "</svg>"
        ),
        "starburst-fireworks": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<g stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
            '<line x1="32" y1="10" x2="32" y2="21"/><line x1="32" y1="43" x2="32" y2="54"/>'
            '<line x1="10" y1="32" x2="21" y2="32"/><line x1="43" y1="32" x2="54" y2="32"/>'
            '<line x1="16" y1="16" x2="24" y2="24"/><line x1="40" y1="40" x2="48" y2="48"/>'
            '<line x1="48" y1="16" x2="40" y2="24"/><line x1="24" y1="40" x2="16" y2="48"/>'
            "</g>"
            '<circle cx="32" cy="32" r="4" fill="#F0A59B"/>'
            "</svg>"
        ),
        "lotus-pond": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M32 16 C39 26 39 36 32 42 C25 36 25 26 32 16 Z" fill="currentColor" fill-opacity="0.92"/>'
            '<path d="M16 28 C25 27 30 33 32 42 C23 41 18 36 16 28 Z" fill="currentColor" fill-opacity="0.65"/>'
            '<path d="M48 28 C39 27 34 33 32 42 C41 41 46 36 48 28 Z" fill="currentColor" fill-opacity="0.65"/>'
            '<path d="M14 44 H50" stroke="#CBE5DF" stroke-opacity="0.6" stroke-width="1.4" stroke-linecap="round"/>'
            "</svg>"
        ),
        "amber-hearth": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M18 48 V32 A14 14 0 0 1 46 32 V48 Z" stroke="currentColor" stroke-opacity="0.52" stroke-width="1.2"/>'
            '<path d="M32 22 C37 29 39 33 39 37 A7 7 0 0 1 25 37 C25 33 27 29 32 22 Z" fill="currentColor" fill-opacity="0.92"/>'
            '<path d="M32 31 C34.2 34 35 36 35 37.5 A3 3 0 0 1 29 37.5 C29 36 29.8 34 32 31 Z" fill="#FFF2D6"/>'
            "</svg>"
        ),
        "terracotta-sun": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<circle cx="32" cy="27" r="10" fill="currentColor" fill-opacity="0.9"/>'
            '<path d="M12 46 Q32 30 52 46" stroke="#6B7E68" stroke-width="2" stroke-linecap="round" fill="none"/>'
            '<line x1="12" y1="49" x2="52" y2="49" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.2"/>'
            "</svg>"
        ),
        "matcha-mist": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<path d="M47 22 A19 19 0 1 0 50 38" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-opacity="0.86"/>'
            '<circle cx="32" cy="32" r="2.6" fill="#4D6E55" fill-opacity="0.65"/>'
            "</svg>"
        ),
        "rose-quartz": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<polygon points="32,12 49,26 32,52 15,26" fill="#D9AEB9" fill-opacity="0.34" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>'
            '<polyline points="15,26 32,30 49,26" stroke="currentColor" stroke-opacity="0.65" stroke-width="1"/>'
            '<line x1="32" y1="12" x2="32" y2="52" stroke="currentColor" stroke-opacity="0.45" stroke-width="1"/>'
            "</svg>"
        ),
        "slate-monograph": (
            '<svg class="emblem-svg" viewBox="0 0 64 64" fill="none">'
            '<ellipse cx="32" cy="32" rx="22" ry="15" transform="rotate(-14 32 32)" stroke="currentColor" stroke-opacity="0.42" stroke-width="1.1"/>'
            '<ellipse cx="32" cy="32" rx="14" ry="9" transform="rotate(-14 32 32)" stroke="currentColor" stroke-opacity="0.68" stroke-width="1.2"/>'
            '<circle cx="32" cy="32" r="3" fill="currentColor"/>'
            "</svg>"
        ),
    }
    return emblems.get(theme_id, emblems["midnight-galaxy"])
