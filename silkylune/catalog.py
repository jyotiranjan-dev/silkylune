"""Allowlisted occasions, visual themes, message presets, and limits for Silkylune."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple


# Consistent validation limits across UI, server validation, DB checks, and tests.
LIMITS: Dict[str, int] = {
    "recipient_name_min": 1,
    "recipient_name_max": 60,
    "sender_name_max": 60,
    "message_min": 1,
    "message_max": 500,
    "personal_note_max": 300,
    "final_quote_max": 180,
    "share_note_max": 200,
    "report_note_max": 400,
}

# Routes that must never be shadowed by a greeting short code.
RESERVED_PATHS = frozenset(
    {
        "",
        "create",
        "preview",
        "gallery",
        "about",
        "help",
        "privacy",
        "terms",
        "manage",
        "report",
        "admin",
        "api",
        "static",
        "favicon.svg",
        "favicon.ico",
        "robots.txt",
        "health",
    }
)


@dataclass(frozen=True)
class Occasion:
    id: str
    label: str
    headline_template: str
    opening_template: str
    description: str
    is_active: bool


@dataclass(frozen=True)
class Theme:
    id: str
    name: str
    style_group: str
    mood: str
    description: str
    animation_preset: str
    layout_style: str
    motion_label: str
    bg_hex: str
    surface_hex: str
    accent_hex: str
    secondary_hex: str
    text_hex: str
    muted_hex: str


@dataclass(frozen=True)
class MessagePreset:
    id: str
    occasion: str
    tone: str
    label: str
    text: str
    final_quote: str


OCCASIONS: Tuple[Occasion, ...] = (
    Occasion(
        id="new-year",
        label="New Year",
        headline_template="Happy New Year, {name}!",
        opening_template="A little surprise for you, {name}.",
        description="Welcome the year ahead with warmth, quiet light, and a thoughtful note.",
        is_active=True,
    ),
    Occasion(
        id="birthday",
        label="Birthday",
        headline_template="Happy Birthday, {name}!",
        opening_template="A birthday surprise is waiting, {name}.",
        description="Celebrate someone's day with a personal reveal.",
        is_active=False,
    ),
    Occasion(
        id="friendship",
        label="Friendship",
        headline_template="Thinking of you, {name}.",
        opening_template="A quiet thank-you for you, {name}.",
        description="Remind a close friend why they matter.",
        is_active=False,
    ),
    Occasion(
        id="anniversary",
        label="Anniversary",
        headline_template="Happy Anniversary, {name}.",
        opening_template="A keepsake moment for you, {name}.",
        description="Mark another chapter together with elegance.",
        is_active=False,
    ),
    Occasion(
        id="congratulations",
        label="Congratulations",
        headline_template="Well done, {name}!",
        opening_template="Something celebratory for you, {name}.",
        description="Honor a milestone big or small.",
        is_active=False,
    ),
    Occasion(
        id="just-because",
        label="Just because",
        headline_template="For you, {name}.",
        opening_template="A small pause in your day, {name}.",
        description="Send a kind word without waiting for a date.",
        is_active=False,
    ),
)

THEMES: Tuple[Theme, ...] = (
    Theme(
        id="midnight-galaxy",
        name="Midnight Galaxy",
        style_group="Cosmic",
        mood="Orbital and calm",
        description="Drifting starfields, tilted orbital rings, and a fleeting shooting star.",
        animation_preset="starlight-drift",
        layout_style="orbital",
        motion_label="Orbit & glint",
        bg_hex="#0B0C14",
        surface_hex="#151829",
        accent_hex="#A99AE8",
        secondary_hex="#D9D9E5",
        text_hex="#F5F3FA",
        muted_hex="#B5B2C8",
    ),
    Theme(
        id="aurora-borealis",
        name="Aurora Borealis",
        style_group="Cosmic",
        mood="Luminous northern sky",
        description="Sweeping emerald and violet light curtains above a quiet pine ridge.",
        animation_preset="aurora-wave",
        layout_style="frosted",
        motion_label="Northern wave",
        bg_hex="#07131A",
        surface_hex="#0F2028",
        accent_hex="#7AE2C2",
        secondary_hex="#B39CF0",
        text_hex="#F2FBF8",
        muted_hex="#A9C7BF",
    ),
    Theme(
        id="paper-lanterns",
        name="Paper Lanterns",
        style_group="Festive",
        mood="Warm twilight sky",
        description="Glowing amber paper lanterns gently rising into a deep evening sky.",
        animation_preset="lantern-rise",
        layout_style="poetic",
        motion_label="Rising lanterns",
        bg_hex="#141120",
        surface_hex="#21192E",
        accent_hex="#F2B86B",
        secondary_hex="#FFDFA8",
        text_hex="#FDF5E8",
        muted_hex="#D1BCA2",
    ),
    Theme(
        id="golden-celebration",
        name="Golden Celebration",
        style_group="Festive",
        mood="Art-Deco festive",
        description="Rotating champagne starburst lines, rising embers, and filigree framing.",
        animation_preset="gold-shimmer",
        layout_style="deco",
        motion_label="Starburst shimmer",
        bg_hex="#0E0D0C",
        surface_hex="#1B1814",
        accent_hex="#D6B779",
        secondary_hex="#EFE2C4",
        text_hex="#FBF7EE",
        muted_hex="#C9BEA7",
    ),
    Theme(
        id="romantic-glow",
        name="Romantic Glow",
        style_group="Warm",
        mood="Silk bokeh letter",
        description="Floating rose bokeh orbs framing a warm wax-seal letter card.",
        animation_preset="warm-pulse",
        layout_style="letter",
        motion_label="Soft bokeh",
        bg_hex="#170E18",
        surface_hex="#251727",
        accent_hex="#E2A4B7",
        secondary_hex="#F4DCE3",
        text_hex="#FCF4F6",
        muted_hex="#CCB5BE",
    ),
    Theme(
        id="floral-dreams",
        name="Floral Dreams",
        style_group="Warm",
        mood="Botanical petals",
        description="Swaying botanical branches with softly drifting blush petals.",
        animation_preset="soft-bloom",
        layout_style="botanical",
        motion_label="Falling petals",
        bg_hex="#0F1815",
        surface_hex="#182520",
        accent_hex="#E5B8BE",
        secondary_hex="#F2EBDD",
        text_hex="#F7F4EE",
        muted_hex="#B8C4BD",
    ),
    Theme(
        id="cinematic-night",
        name="Cinematic Night",
        style_group="Cosmic",
        mood="Widescreen film",
        description="Anamorphic letterbox bars, mountain skyline, and sweeping horizon light.",
        animation_preset="horizon-lift",
        layout_style="cinema",
        motion_label="Cinema sweep",
        bg_hex="#080D1A",
        surface_hex="#121A2E",
        accent_hex="#9FB4E8",
        secondary_hex="#C4B8EC",
        text_hex="#F2F5FC",
        muted_hex="#AAB6CF",
    ),
    Theme(
        id="lunar-dream",
        name="Lunar Dream",
        style_group="Cosmic",
        mood="Eclipse & mist",
        description="Pulsing pearl moon halo, drifting silver mist, and constellation threads.",
        animation_preset="moon-halo",
        layout_style="eclipse",
        motion_label="Moon pulse",
        bg_hex="#101225",
        surface_hex="#1C2038",
        accent_hex="#D1C7F5",
        secondary_hex="#EEEAF8",
        text_hex="#F7F5FD",
        muted_hex="#C1BCD6",
    ),
    Theme(
        id="minimal-elegance",
        name="Minimal Elegance",
        style_group="Minimal",
        mood="Editorial gallery",
        description="Architectural grid lines and a quiet ivory light sweep—zero clutter.",
        animation_preset="gentle-fade",
        layout_style="editorial",
        motion_label="Light sweep",
        bg_hex="#111216",
        surface_hex="#1B1D23",
        accent_hex="#ECEAE4",
        secondary_hex="#C8C9D1",
        text_hex="#F6F5F1",
        muted_hex="#B4B5BE",
    ),
    Theme(
        id="soft-pastel",
        name="Soft Pastel",
        style_group="Minimal",
        mood="Daylight arch",
        description="Morphing lavender and sky watercolor clouds framed in a playful arch.",
        animation_preset="pastel-float",
        layout_style="arch",
        motion_label="Cloud drift",
        bg_hex="#EDEBF7",
        surface_hex="#F8F6FC",
        accent_hex="#6856B8",
        secondary_hex="#47669C",
        text_hex="#1C1B29",
        muted_hex="#54516A",
    ),
    Theme(
        id="winter-snowfall",
        name="Winter Snowfall",
        style_group="Cosmic",
        mood="Alpine frost & quiet",
        description="Layered slow snowfall drifting over a twilight mountain ridge and frosted glass.",
        animation_preset="snow-drift",
        layout_style="snowglass",
        motion_label="Gentle snowfall",
        bg_hex="#0B1420",
        surface_hex="#132030",
        accent_hex="#B8DCF4",
        secondary_hex="#E6F2FB",
        text_hex="#F3F8FC",
        muted_hex="#AEC3D6",
    ),
    Theme(
        id="emerald-velvet",
        name="Emerald Velvet",
        style_group="Festive",
        mood="Heirloom jewel & gold",
        description="Deep forest velvet framed in antique brass filigree and warm candlelight.",
        animation_preset="velvet-glow",
        layout_style="heirloom",
        motion_label="Candle shimmer",
        bg_hex="#071612",
        surface_hex="#0E241E",
        accent_hex="#E2C281",
        secondary_hex="#F4E6C5",
        text_hex="#FBF6EC",
        muted_hex="#B9C9C0",
    ),
    Theme(
        id="champagne-sparkle",
        name="Champagne Sparkle",
        style_group="Festive",
        mood="Warm soirée toast",
        description="Ascending rose-gold bubbles and soft celebratory shimmer for midnight wishes.",
        animation_preset="champagne-rise",
        layout_style="confetti",
        motion_label="Effervescent rise",
        bg_hex="#120E0B",
        surface_hex="#1D1712",
        accent_hex="#F0C9A0",
        secondary_hex="#F8DFC6",
        text_hex="#FCF4EB",
        muted_hex="#CEBDA9",
    ),
    Theme(
        id="cherry-blossom",
        name="Cherry Blossom",
        style_group="Warm",
        mood="Soft sakura dawn",
        description="Sunlit blush paper with a delicate plum branch and drifting cherry petals.",
        animation_preset="sakura-fall",
        layout_style="sakura",
        motion_label="Drifting sakura",
        bg_hex="#F7EEF2",
        surface_hex="#FFF9FB",
        accent_hex="#B84D70",
        secondary_hex="#E8A8BD",
        text_hex="#2E1A24",
        muted_hex="#6D4C5A",
    ),
    Theme(
        id="sunset-horizon",
        name="Sunset Horizon",
        style_group="Warm",
        mood="Golden hour tide",
        description="Amber twilight melting into calm rose-violet water with soft shimmer ripples.",
        animation_preset="horizon-glow",
        layout_style="horizon",
        motion_label="Warm dusk glow",
        bg_hex="#171024",
        surface_hex="#241833",
        accent_hex="#F4A57B",
        secondary_hex="#F0B7C5",
        text_hex="#FDF4EE",
        muted_hex="#D1B5B9",
    ),
    Theme(
        id="ivory-calligraphy",
        name="Ivory Calligraphy",
        style_group="Minimal",
        mood="Fine letterpress",
        description="Warm cotton-ivory stationery with drifting sunlit shadow and engraved bronze rules.",
        animation_preset="sun-shadow",
        layout_style="stationery",
        motion_label="Sunlit shadow",
        bg_hex="#F4EFE6",
        surface_hex="#FBF8F3",
        accent_hex="#8E6B3E",
        secondary_hex="#C8B08A",
        text_hex="#1F1C18",
        muted_hex="#635B50",
    ),
    Theme(
        id="sapphire-starlight",
        name="Sapphire Starlight",
        style_group="Cosmic",
        mood="Royal astrolabe chart",
        description="Deep sapphire velvet patterned with slowly turning brass astrolabe rings and crisp diamond stars.",
        animation_preset="astrolabe-turn",
        layout_style="astrolabe",
        motion_label="Astrolabe turn",
        bg_hex="#081229",
        surface_hex="#101F3F",
        accent_hex="#E5CA8C",
        secondary_hex="#CFD9F0",
        text_hex="#F4F6FB",
        muted_hex="#B8C7E2",
    ),
    Theme(
        id="bioluminescent-tide",
        name="Bioluminescent Tide",
        style_group="Cosmic",
        mood="Luminous midnight sea",
        description="Gentle ocean swells lit from within by glowing cyan ripples and drifting sea-lights.",
        animation_preset="tide-glow",
        layout_style="tidal",
        motion_label="Tidal glow",
        bg_hex="#04141B",
        surface_hex="#0A222C",
        accent_hex="#6EE2E6",
        secondary_hex="#B6F0F2",
        text_hex="#EFFBFC",
        muted_hex="#A4CDD2",
    ),
    Theme(
        id="crimson-gala",
        name="Crimson Gala",
        style_group="Festive",
        mood="Black-tie burgundy",
        description="Rich merlot velvet curtains washed in champagne light with floating antique-gold dust.",
        animation_preset="curtain-sheen",
        layout_style="theater",
        motion_label="Velvet shimmer",
        bg_hex="#1E0810",
        surface_hex="#2E0F1A",
        accent_hex="#D9B675",
        secondary_hex="#F5E7C8",
        text_hex="#FBF3E8",
        muted_hex="#D7B9BE",
    ),
    Theme(
        id="starburst-fireworks",
        name="Starburst Fireworks",
        style_group="Festive",
        mood="Midnight sky bloom",
        description="Graceful slow-blooming gold and soft-coral firework arcs over a quiet city skyline.",
        animation_preset="firework-bloom",
        layout_style="firework",
        motion_label="Slow fireworks",
        bg_hex="#090E1D",
        surface_hex="#121930",
        accent_hex="#F2CB88",
        secondary_hex="#F0A59B",
        text_hex="#F6F4EF",
        muted_hex="#B8C0D6",
    ),
    Theme(
        id="lotus-pond",
        name="Lotus Pond",
        style_group="Warm",
        mood="Jade water & blush",
        description="Calm dusk jade water with expanding concentric ripples and floating coral-blush lotus petals.",
        animation_preset="ripple-calm",
        layout_style="pond",
        motion_label="Water ripples",
        bg_hex="#0A1C1A",
        surface_hex="#122A27",
        accent_hex="#F2BAC4",
        secondary_hex="#CBE5DF",
        text_hex="#F4F8F6",
        muted_hex="#B2CCC7",
    ),
    Theme(
        id="amber-hearth",
        name="Amber Hearth",
        style_group="Warm",
        mood="Fireside candlelit",
        description="Espresso-warm twilight bathed in honey-amber light rays and floating golden dust motes.",
        animation_preset="hearth-drift",
        layout_style="hearth",
        motion_label="Warm motes",
        bg_hex="#1A0F0A",
        surface_hex="#291911",
        accent_hex="#F0AE68",
        secondary_hex="#F9DFC0",
        text_hex="#FCF4EA",
        muted_hex="#D4BDA8",
    ),
    Theme(
        id="terracotta-sun",
        name="Terracotta Sun",
        style_group="Warm",
        mood="Sunlit clay arches",
        description="Warm sun-bleached plaster layered with terracotta hills and drifting afternoon sunlight.",
        animation_preset="warm-drift",
        layout_style="mediterranean",
        motion_label="Afternoon sun",
        bg_hex="#F6EFE7",
        surface_hex="#FCF8F4",
        accent_hex="#B05B43",
        secondary_hex="#6B7E68",
        text_hex="#2B1F19",
        muted_hex="#645247",
    ),
    Theme(
        id="matcha-mist",
        name="Matcha Mist",
        style_group="Minimal",
        mood="Japanese zen washi",
        description="Soft matcha-tinted paper brushed with drifting mist and gently swaying bamboo leaves.",
        animation_preset="mist-sway",
        layout_style="zen",
        motion_label="Bamboo mist",
        bg_hex="#EEF2EC",
        surface_hex="#F8FAF7",
        accent_hex="#4D6E55",
        secondary_hex="#9DB4A0",
        text_hex="#1F2B23",
        muted_hex="#4E5E52",
    ),
    Theme(
        id="rose-quartz",
        name="Rose Quartz",
        style_group="Minimal",
        mood="Pearlescent crystal",
        description="Silky blush-alabaster glass crossed by delicate faceted planes and a pearl sheen.",
        animation_preset="prism-sheen",
        layout_style="quartz",
        motion_label="Pearl sheen",
        bg_hex="#FAF3F4",
        surface_hex="#FFFBFB",
        accent_hex="#9E4F6E",
        secondary_hex="#D9AEB9",
        text_hex="#2A1D23",
        muted_hex="#6A535C",
    ),
    Theme(
        id="slate-monograph",
        name="Slate Monograph",
        style_group="Minimal",
        mood="Modern editorial",
        description="Architectural cool slate layered with slowly shifting steel-blue contour topography.",
        animation_preset="contour-drift",
        layout_style="monograph",
        motion_label="Contour drift",
        bg_hex="#13171D",
        surface_hex="#1C222B",
        accent_hex="#93AFCB",
        secondary_hex="#CFD8E2",
        text_hex="#EEF2F6",
        muted_hex="#AEB9C6",
    ),
)

MESSAGE_TONES: Tuple[str, ...] = ("Warm", "Friendly", "Funny", "Romantic", "Poetic", "Formal")

# Original New Year messages written specifically for Silkylune.
MESSAGE_PRESETS: Tuple[MessagePreset, ...] = (
    MessagePreset(
        id="ny-warm-1",
        occasion="new-year",
        tone="Warm",
        label="Gentle beginnings",
        text=(
            "Wishing you a year filled with calm mornings, steady joy, and the kind of small "
            "moments that stay with you long after the season passes. May the months ahead feel "
            "lighter, kinder, and deeply yours."
        ),
        final_quote="Here is to quiet peace and bright new chapters.",
    ),
    MessagePreset(
        id="ny-warm-2",
        occasion="new-year",
        tone="Warm",
        label="Grateful for you",
        text=(
            "As this year turns a new page, I wanted to pause and tell you how thankful I am "
            "for having you in my life. May the coming year return every bit of warmth and "
            "thoughtfulness you share with others."
        ),
        final_quote="Good people make every season feel brighter.",
    ),
    MessagePreset(
        id="ny-friendly-1",
        occasion="new-year",
        tone="Friendly",
        label="Cheers to more memories",
        text=(
            "Happy New Year! Hoping the next twelve months bring great conversations, unexpected "
            "adventures, good coffee, and plenty of reasons to laugh. Let us make sure we catch "
            "up properly very soon."
        ),
        final_quote="New year, same great company.",
    ),
    MessagePreset(
        id="ny-funny-1",
        occasion="new-year",
        tone="Funny",
        label="Realistic resolutions",
        text=(
            "May your new year be brighter than your phone screen at 2 a.m., your plans actually "
            "make it out of the group chat, and your resolutions survive at least until February. "
            "Wishing you a genuinely wonderful year ahead."
        ),
        final_quote="Progress counts, even if it starts next Monday.",
    ),
    MessagePreset(
        id="ny-romantic-1",
        occasion="new-year",
        tone="Romantic",
        label="Every season with you",
        text=(
            "Out of every moment this past year gave me, the ones shared with you are the ones "
            "I keep coming back to. Stepping into a brand new year feels effortless knowing I get "
            "to keep making memories beside you."
        ),
        final_quote="My favorite place to begin again is right beside you.",
    ),
    MessagePreset(
        id="ny-poetic-1",
        occasion="new-year",
        tone="Poetic",
        label="Beneath a quiet sky",
        text=(
            "Another orbit closes softly, leaving behind the lessons we needed and the light we "
            "kept. May this new sky open wide above you—generous with wonder, gentle with time, "
            "and full of silver mornings."
        ),
        final_quote="Every lantern waits for a single spark.",
    ),
    MessagePreset(
        id="ny-formal-1",
        occasion="new-year",
        tone="Formal",
        label="Sincere wishes",
        text=(
            "Please accept my warmest wishes for the coming year. May it bring you good health, "
            "clarity in every endeavor, and rewarding milestones ahead. Thank you for the goodwill "
            "and collaboration throughout the past year."
        ),
        final_quote="Wishing you a peaceful and prosperous New Year.",
    ),
)

ALLOWED_EFFECT_KEYS: Tuple[str, ...] = (
    "starlight",
    "reveal_glow",
    "floating_sparkles",
    "sound_enabled",
)

DEFAULT_EFFECTS: Dict[str, bool] = {
    "starlight": True,
    "reveal_glow": True,
    "floating_sparkles": False,
    "sound_enabled": False,
}

REPORT_REASONS: Tuple[Tuple[str, str], ...] = (
    ("harassment", "Harassment or hateful content"),
    ("spam", "Spam or unwanted promotion"),
    ("impersonation", "Impersonation or misleading sender"),
    ("inappropriate", "Inappropriate or unsafe content"),
    ("other", "Other concern"),
)

STYLE_GROUPS: Tuple[str, ...] = ("All", "Cosmic", "Warm", "Festive", "Minimal")

OCCASION_MAP: Dict[str, Occasion] = {item.id: item for item in OCCASIONS}
ACTIVE_OCCASION_IDS = frozenset(item.id for item in OCCASIONS if item.is_active)
THEME_MAP: Dict[str, Theme] = {item.id: item for item in THEMES}
THEME_IDS = frozenset(THEME_MAP.keys())
PRESET_MAP: Dict[str, MessagePreset] = {item.id: item for item in MESSAGE_PRESETS}
REPORT_REASON_IDS = frozenset(code for code, _ in REPORT_REASONS)


def get_theme(theme_id: str) -> Theme:
    return THEME_MAP.get(theme_id, THEMES[0])


def get_occasion(occasion_id: str) -> Occasion:
    return OCCASION_MAP.get(occasion_id, OCCASIONS[0])


def format_opening(occasion_id: str, recipient_name: str) -> str:
    occasion = get_occasion(occasion_id)
    return occasion.opening_template.format(name=recipient_name)


def format_headline(occasion_id: str, recipient_name: str) -> str:
    occasion = get_occasion(occasion_id)
    return occasion.headline_template.format(name=recipient_name)


def default_catalog_payload() -> Dict[str, object]:
    return {
        "limits": LIMITS,
        "occasions": [
            {
                "id": o.id,
                "label": o.label,
                "description": o.description,
                "is_active": o.is_active,
            }
            for o in OCCASIONS
        ],
        "themes": [
            {
                "id": t.id,
                "name": t.name,
                "style_group": t.style_group,
                "mood": t.mood,
                "description": t.description,
                "animation_preset": t.animation_preset,
                "layout_style": t.layout_style,
                "motion_label": t.motion_label,
                "palette": {
                    "bg": t.bg_hex,
                    "surface": t.surface_hex,
                    "accent": t.accent_hex,
                    "secondary": t.secondary_hex,
                    "text": t.text_hex,
                    "muted": t.muted_hex,
                },
            }
            for t in THEMES
        ],
        "tones": list(MESSAGE_TONES),
        "messages": [
            {
                "id": m.id,
                "occasion": m.occasion,
                "tone": m.tone,
                "label": m.label,
                "text": m.text,
                "final_quote": m.final_quote,
            }
            for m in MESSAGE_PRESETS
        ],
        "effects": list(ALLOWED_EFFECT_KEYS),
        "default_effects": dict(DEFAULT_EFFECTS),
    }
