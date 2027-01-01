"""Page renderers for all Silkylune HTML routes."""

from __future__ import annotations

import json
import urllib.parse
from typing import Any, Dict, List, Mapping, Optional

from .catalog import (
    DEFAULT_EFFECTS,
    LIMITS,
    MESSAGE_PRESETS,
    MESSAGE_TONES,
    OCCASIONS,
    REPORT_REASONS,
    STYLE_GROUPS,
    THEMES,
    format_headline,
    format_opening,
    get_occasion,
    get_theme,
)
from .db import GreetingRecord
from .templates import (
    esc,
    render_brand,
    render_document,
    render_theme_card,
    render_theme_thumb,
    wordmark_svg,
)
from .theme_art import render_theme_emblem, render_theme_scene


def _safe_json_for_script(data: object) -> str:
    """Serialize JSON safely for embedding inside a <script type='application/json'> tag."""
    raw = json.dumps(data, ensure_ascii=False)
    return raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def build_share_url(base_url: str, code: str) -> str:
    return f"{base_url.rstrip('/')}/{code}"


def build_whatsapp_url(share_text: str) -> str:
    return f"https://wa.me/?text={urllib.parse.quote(share_text, safe='')}"


def render_homepage(base_url: str) -> str:
    theme_count = len(THEMES)
    hero_showcase_ids = (
        "midnight-galaxy",
        "emerald-velvet",
        "aurora-borealis",
        "cherry-blossom",
        "paper-lanterns",
        "ivory-calligraphy",
    )
    hero_themes = [get_theme(tid) for tid in hero_showcase_ids]
    hero_scenes = "".join(
        f'<div class="hero-scene-slot{" is-active" if idx == 0 else ""}" data-hero-theme-scene="{esc(t.id)}">'
        f'{render_theme_scene(t.id, variant="preview")}'
        "</div>"
        for idx, t in enumerate(hero_themes)
    )
    hero_swatches = "".join(
        f'<button type="button" class="hero-swatch{" is-active" if idx == 0 else ""}" '
        f'data-hero-theme="{esc(t.id)}" data-hero-name="{esc(t.name)}" '
        f'data-hero-layout="layout-{esc(t.layout_style)}" '
        f'data-hero-preview-href="/preview?demo=1&amp;theme={esc(t.id)}" '
        f'aria-label="Preview {esc(t.name)} theme">'
        f'<span class="swatch-dot" style="background:{esc(t.accent_hex)}"></span>'
        f'<span class="swatch-label">{esc(t.name.split()[0])}</span>'
        "</button>"
        for idx, t in enumerate(hero_themes)
    )

    showcase_ids = (
        "emerald-velvet",
        "cherry-blossom",
        "aurora-borealis",
        "champagne-sparkle",
        "winter-snowfall",
        "ivory-calligraphy",
    )
    preview_themes = [get_theme(tid) for tid in showcase_ids]
    theme_cards = "".join(
        render_theme_card(theme, sample_name="Maya") for theme in preview_themes
    )

    occasion_tiles = "".join(
        f"""
        <div class="occasion-tile{" is-active" if occ.is_active else " is-soon"}" role="listitem">
          <span class="occasion-name">{esc(occ.label)}</span>
          <span class="occasion-badge">{"Available now" if occ.is_active else "Soon"}</span>
        </div>
        """
        for occ in OCCASIONS
    )

    body = f"""
    <section class="hero celestial-canvas">
      <div class="hero-stars" aria-hidden="true"></div>
      <div class="hero-halo" aria-hidden="true"></div>
      <div class="container hero-grid">
        <div class="hero-copy">
          <p class="eyebrow">Personalized digital greetings</p>
          <h1 class="hero-title">Make someone's moment unforgettable.</h1>
          <p class="hero-subtitle">
            Choose from {theme_count} distinct animated themes, add their name and a personal note, and send a short private link that unfolds like a keepsake on any phone.
          </p>
          <div class="hero-actions hero-actions--pair">
            <a class="btn btn-primary btn-lg" href="/create">Create a greeting</a>
            <a class="btn btn-secondary btn-lg" href="/gallery">Explore {theme_count} themes</a>
          </div>
          <p class="hero-footnote">Ready in under a minute &middot; Private by link &middot; No account required</p>
        </div>
        <div class="hero-preview-wrap" aria-label="Interactive example greeting preview">
          <div class="hero-preview-frame theme-midnight-galaxy layout-orbital" id="hero-preview-frame">
            <div class="hero-scene-stack" aria-hidden="true">
              {hero_scenes}
            </div>
            <div class="hero-preview-content">
              <p class="preview-eyebrow" id="hero-theme-label">Midnight Galaxy &middot; Live animation</p>
              <p class="preview-opening">A little surprise for you, Maya.</p>
              <p class="preview-snippet">
                "Wishing you calm mornings, steady joy, and the kind of small moments that stay with you."
              </p>
              <a class="btn btn-primary btn-sm" id="hero-preview-cta" href="/preview?demo=1&amp;theme=midnight-galaxy">Open animated preview</a>
            </div>
          </div>
          <div class="hero-swatch-row" role="group" aria-label="Switch hero preview theme">
            {hero_swatches}
          </div>
        </div>
      </div>
    </section>

    <section class="highlights-strip" aria-label="At a glance">
      <div class="container highlights-grid">
        <div class="highlight-item">
          <span class="highlight-value">{theme_count}</span>
          <span class="highlight-label">Animated themes, each with its own motion</span>
        </div>
        <div class="highlight-item">
          <span class="highlight-value">1 min</span>
          <span class="highlight-label">From a blank page to a link you can send</span>
        </div>
        <div class="highlight-item">
          <span class="highlight-value">0</span>
          <span class="highlight-label">Accounts, feeds or tracking</span>
        </div>
      </div>
    </section>

    <section id="how-it-works" class="section">
      <div class="container">
        <div class="section-header">
          <p class="eyebrow">How it works</p>
          <h2 class="section-title">Three quiet steps from thought to surprise.</h2>
        </div>
        <div class="steps-grid">
          <article class="card step-card">
            <span class="step-num" aria-hidden="true">01</span>
            <h3 class="card-title">Personalize</h3>
            <p class="card-text">Enter their name, pick an original message or write your own, and choose from {theme_count} distinct animated styles.</p>
          </article>
          <article class="card step-card">
            <span class="step-num" aria-hidden="true">02</span>
            <h3 class="card-title">Create link</h3>
            <p class="card-text">Silkylune saves your greeting behind a short, opaque link with no personal details inside the URL.</p>
          </article>
          <article class="card step-card">
            <span class="step-num" aria-hidden="true">03</span>
            <h3 class="card-title">Share</h3>
            <p class="card-text">Copy the link or send it straight on WhatsApp. When they tap it, their greeting unfolds right on their phone.</p>
          </article>
        </div>
      </div>
    </section>

    <section class="section section-muted">
      <div class="container">
        <div class="section-header section-header-row">
          <div>
            <p class="eyebrow">Animated templates</p>
            <h2 class="section-title">Every theme has its own mood, frame, and motion.</h2>
          </div>
          <a class="btn btn-tertiary" href="/gallery">Explore all {theme_count} themes &rarr;</a>
        </div>
        <div class="theme-grid theme-grid--home">
          {theme_cards}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-header">
          <p class="eyebrow">Occasions</p>
          <h2 class="section-title">New Year is live. More milestones are on the way.</h2>
          <p class="section-subtitle">Every occasion gets its own greeting templates, wording and reveal moments.</p>
        </div>
        <div class="occasion-strip" role="list" aria-label="Occasions">
          {occasion_tiles}
        </div>
      </div>
    </section>

    <section class="section section-muted">
      <div class="container">
        <div class="callout-card">
          <div class="callout-copy">
            <p class="eyebrow">See what they receive</p>
            <h2 class="section-title">A personal reveal crafted for small screens.</h2>
            <p class="section-subtitle">
              No clutter, no sign-in walls, no autoplay sound. From rising paper lanterns and sweeping auroras to minimalist gallery sweeps and falling petals—your words always stay at the center.
            </p>
            <div class="hero-actions">
              <a class="btn btn-primary" href="/preview?demo=1&amp;theme=aurora-borealis">Preview Aurora Borealis</a>
              <a class="btn btn-secondary" href="/preview?demo=1&amp;theme=paper-lanterns">Preview Paper Lanterns</a>
            </div>
          </div>
          <div class="callout-phones" aria-hidden="true">
            <div class="phone-screen phone-screen--back theme-paper-lanterns layout-poetic">
              {render_theme_scene("paper-lanterns", variant="thumb")}
              <div class="phone-copy">
                <span class="phone-eyebrow">New Year</span>
                <span class="phone-name">Maya</span>
              </div>
            </div>
            <div class="phone-screen phone-screen--front theme-aurora-borealis layout-frosted">
              {render_theme_scene("aurora-borealis", variant="thumb")}
              <div class="phone-copy">
                <span class="phone-eyebrow">Happy New Year</span>
                <span class="phone-name">Daniel</span>
                <span class="phone-line"></span>
                <span class="phone-caption">Open surprise</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section final-cta">
      <div class="container final-cta-inner">
        <h2 class="section-title">Send something more personal.</h2>
        <p class="section-subtitle">Create a thoughtful animated greeting in under a minute and share it anywhere.</p>
        <a class="btn btn-primary btn-lg" href="/create">Create a greeting</a>
      </div>
    </section>
    """
    return render_document(
        title="Silkylune — Make someone's moment unforgettable",
        description="Create personalized animated digital greetings and share them with short, private links.",
        body_html=body,
        active_path="/",
    )


def render_gallery_page(selected_style: str = "All", selected_occasion: str = "all") -> str:
    style = selected_style if selected_style in STYLE_GROUPS else "All"
    occasion = selected_occasion if selected_occasion in {"all", "new-year"} else "all"

    filtered_themes = [
        t
        for t in THEMES
        if (style == "All" or t.style_group == style)
        and (occasion == "all" or occasion == "new-year")
    ]

    style_chips = "".join(
        f'<a class="filter-chip{" is-active" if style == grp else ""}" '
        f'href="/gallery?style={esc(grp)}&amp;occasion={esc(occasion)}">{esc(grp)}</a>'
        for grp in STYLE_GROUPS
    )

    if filtered_themes:
        cards_html = '<div class="theme-grid theme-grid--gallery">' + "".join(
            render_theme_card(theme, sample_name="Noah", heading_level="h2")
            for theme in filtered_themes
        ) + "</div>"
    else:
        cards_html = """
        <div class="empty-state card">
          <h2>No themes match that filter</h2>
          <p>Try viewing all styles to explore every approved Silkylune theme.</p>
          <a class="btn btn-primary" href="/gallery">Show all themes</a>
        </div>
        """

    body = f"""
    <section class="page-section">
      <div class="container">
        <div class="page-intro">
          <p class="eyebrow">Approved templates</p>
          <h1 class="page-title">Explore themes</h1>
          <p class="page-subtitle">
            Every Silkylune greeting uses a curated visual theme crafted for calm contrast and mobile readability. Private user greetings are never listed here.
          </p>
        </div>

        <div class="filter-bar" role="region" aria-label="Filter themes">
          <div class="filter-group" role="group" aria-label="Filter by visual style">
            {style_chips}
          </div>
          <p class="filter-count" aria-live="polite">{len(filtered_themes)} of {len(THEMES)} themes</p>
        </div>

        {cards_html}
      </div>
    </section>
    """
    return render_document(
        title="Explore themes — Silkylune",
        description="Browse approved Silkylune greeting themes crafted for New Year and calm digital reveals.",
        body_html=body,
        active_path="/gallery",
    )


def render_create_page(
    *,
    values: Optional[Mapping[str, Any]] = None,
    errors: Optional[Mapping[str, str]] = None,
    selected_theme_override: Optional[str] = None,
) -> str:
    vals = dict(values or {})
    errs = dict(errors or {})

    occasion = str(vals.get("occasion") or "new-year")
    template_id = str(selected_theme_override or vals.get("template_id") or "midnight-galaxy")
    if template_id not in {t.id for t in THEMES}:
        template_id = "midnight-galaxy"
    recipient_name = str(vals.get("recipient_name") or "")
    sender_name = str(vals.get("sender_name") or "")
    message = str(vals.get("message") or "")
    personal_note = str(vals.get("personal_note") or "")
    final_quote = str(vals.get("final_quote") or "")
    raw_settings = vals.get("settings")
    if isinstance(raw_settings, Mapping):
        effects = {k: bool(raw_settings.get(k, DEFAULT_EFFECTS[k])) for k in DEFAULT_EFFECTS}
    else:
        effects = dict(DEFAULT_EFFECTS)

    occasion_strip = "".join(
        f"""
        <label class="occasion-chip{" is-selected" if occ.id == occasion and occ.is_active else ""}{"" if occ.is_active else " is-soon"}">
          <input type="radio" name="occasion" value="{esc(occ.id)}"
            {"checked" if occ.id == occasion and occ.is_active else ""}
            {"disabled" if not occ.is_active else ""}>
          <span class="occasion-chip-label">{esc(occ.label)}</span>
          {"" if occ.is_active else '<span class="occasion-chip-tag">Soon</span>'}
        </label>
        """
        for occ in OCCASIONS
    )

    tone_tabs = '<button type="button" class="tone-chip is-active" data-tone="All" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="tone-chip" data-tone="{esc(tone)}" aria-pressed="false">{esc(tone)}</button>'
        for tone in MESSAGE_TONES
    )

    first_suggestion = MESSAGE_PRESETS[0]

    theme_options = "".join(
        f"""
        <label class="theme-option">
          <input type="radio" name="template_id" value="{esc(theme.id)}"
            {"checked" if theme.id == template_id else ""}>
          <span class="theme-option-card">
            {render_theme_thumb(theme, sample_name=recipient_name or "You", size="mini")}
            <span class="theme-option-info">
              <span class="theme-option-name">{esc(theme.name)}</span>
              <span class="theme-option-mood">{esc(theme.mood)}</span>
            </span>
          </span>
        </label>
        """
        for theme in THEMES
    )

    error_summary = ""
    if errs:
        items = "".join(f"<li>{esc(msg)}</li>" for msg in errs.values())
        error_summary = f"""
        <div class="alert alert-danger" role="alert">
          <strong>Please check a few details before creating your greeting:</strong>
          <ul>{items}</ul>
        </div>
        """

    def field_error(key: str) -> str:
        msg = errs.get(key)
        return f'<p class="field-error" id="err-{esc(key)}" role="alert">{esc(msg)}</p>' if msg else ""

    catalog_data = {
        "limits": LIMITS,
        "themes": {
            t.id: {
                "name": t.name,
                "mood": t.mood,
                "animation_preset": t.animation_preset,
                "layout_style": t.layout_style,
                "accent": t.accent_hex,
            }
            for t in THEMES
        },
        "presets": [
            {
                "id": p.id,
                "label": p.label,
                "tone": p.tone,
                "text": p.text,
                "quote": p.final_quote,
            }
            for p in MESSAGE_PRESETS
        ],
    }
    page_data_tag = f'<script id="creator-data" type="application/json">{_safe_json_for_script(catalog_data)}</script>'

    live_emblem_layers = "".join(
        f'<div class="lp-emblem-layer{" is-active" if t.id == template_id else ""}" data-lp-emblem="{esc(t.id)}">'
        f"{render_theme_emblem(t.id)}"
        "</div>"
        for t in THEMES
    )
    live_scene_layers = "".join(
        f'<div class="lp-scene-layer{" is-active" if t.id == template_id else ""}" data-lp-scene="{esc(t.id)}">'
        f'{render_theme_scene(t.id, variant="preview")}'
        "</div>"
        for t in THEMES
    )
    selected_theme = get_theme(template_id)

    body = f"""
    <section class="page-section creator-section">
      <div class="container">
        <div class="page-intro creator-intro">
          <p class="eyebrow">Greeting creator</p>
          <h1 class="page-title">Create a greeting</h1>
          <p class="page-subtitle">Personalize a thoughtful surprise in three quick steps. No account required.</p>
        </div>

        <nav class="wizard-nav" aria-label="Creator steps">
          <ol class="wizard-steps" id="wizard-progress">
            <li class="wizard-step-item">
              <button type="button" class="wizard-step is-active" data-step-indicator="1" aria-current="step">
                <span class="wizard-num">1</span><span class="wizard-label">Details</span>
              </button>
            </li>
            <li class="wizard-step-item">
              <button type="button" class="wizard-step" data-step-indicator="2">
                <span class="wizard-num">2</span><span class="wizard-label">Theme</span>
              </button>
            </li>
            <li class="wizard-step-item">
              <button type="button" class="wizard-step" data-step-indicator="3">
                <span class="wizard-num">3</span><span class="wizard-label">Review</span>
              </button>
            </li>
          </ol>
          <p class="wizard-status sr-only" id="wizard-status" aria-live="polite">Step 1 of 3 &middot; Details</p>
        </nav>

        {error_summary}

        <div class="creator-layout" id="creator-layout" data-active-step="1">
          <form id="creator-form" class="creator-form" method="POST" action="/create" novalidate>
            <input type="hidden" name="_form_submitted" value="1">

            <fieldset class="card creator-panel is-current" data-step="1">
              <legend class="sr-only">Step 1: Details</legend>
              <div class="panel-header">
                <h2 class="panel-title">Who is it for?</h2>
                <p class="panel-subtitle">Their name opens the surprise. Your words come next.</p>
              </div>

              <div class="field-group">
                <span class="field-label" id="occasion-label">Occasion</span>
                <div class="occasion-strip occasion-strip--form" role="radiogroup" aria-labelledby="occasion-label">
                  {occasion_strip}
                </div>
                {field_error("occasion")}
              </div>

              <div class="field-row">
                <div class="field-group">
                  <label class="field-label" for="recipient_name">Recipient's name <span class="required-mark">*</span></label>
                  <input class="input" id="recipient_name" name="recipient_name" type="text"
                    maxlength="{LIMITS['recipient_name_max']}" required
                    autocomplete="off" placeholder="e.g., Maya"
                    value="{esc(recipient_name)}"
                    aria-describedby="hint-recipient{' err-recipient_name' if errs.get('recipient_name') else ''}">
                  <div class="field-meta">
                    <span class="field-hint" id="hint-recipient">Shown on the opening line and headline.</span>
                    <span class="char-count" data-count-for="recipient_name">{len(recipient_name)}/{LIMITS['recipient_name_max']}</span>
                  </div>
                  {field_error("recipient_name")}
                </div>

                <div class="field-group">
                  <label class="field-label" for="sender_name">Your name <span class="optional-mark">(optional)</span></label>
                  <input class="input" id="sender_name" name="sender_name" type="text"
                    maxlength="{LIMITS['sender_name_max']}"
                    autocomplete="off" placeholder="e.g., Alex"
                    value="{esc(sender_name)}">
                  <div class="field-meta">
                    <span class="field-hint">A quiet sign-off beneath the message.</span>
                    <span class="char-count" data-count-for="sender_name">{len(sender_name)}/{LIMITS['sender_name_max']}</span>
                  </div>
                  {field_error("sender_name")}
                </div>
              </div>

              <div class="field-group">
                <label class="field-label" for="message">Message <span class="required-mark">*</span></label>
                <textarea class="textarea" id="message" name="message" rows="5"
                  maxlength="{LIMITS['message_max']}" required
                  placeholder="Write a warm message, or start from an idea below and make it yours..."
                  aria-describedby="hint-message{' err-message' if errs.get('message') else ''}">{esc(message)}</textarea>
                <div class="field-meta">
                  <span class="field-hint" id="hint-message">Keep it sincere and easy to read on a phone.</span>
                  <span class="char-count" data-count-for="message">{len(message)}/{LIMITS['message_max']}</span>
                </div>
                {field_error("message")}
              </div>

              <div class="suggestion-tray" id="suggestion-tray">
                <div class="suggestion-head">
                  <span class="field-label">Need a spark?</span>
                  <div class="tone-row" id="tone-filters" role="group" aria-label="Filter message ideas by tone">
                    {tone_tabs}
                  </div>
                </div>
                <div class="suggestion-card">
                  <div class="suggestion-meta">
                    <span class="suggestion-label" id="suggestion-label">{esc(first_suggestion.label)}</span>
                    <span class="badge" id="suggestion-tone">{esc(first_suggestion.tone)}</span>
                  </div>
                  <p class="suggestion-text" id="suggestion-text">{esc(first_suggestion.text)}</p>
                  <div class="suggestion-actions">
                    <button type="button" class="btn btn-secondary btn-sm" id="suggestion-use">Use this message</button>
                    <button type="button" class="btn btn-tertiary btn-sm" id="suggestion-next">Next idea <span aria-hidden="true">&rarr;</span></button>
                    <span class="suggestion-count" id="suggestion-count">1 of {len(MESSAGE_PRESETS)}</span>
                  </div>
                </div>
              </div>

              <details class="more-fields" id="more-fields"{" open" if errs.get("personal_note") or errs.get("final_quote") else ""}>
                <summary>Add a personal note or closing line <span class="optional-mark">optional</span></summary>
                <div class="more-fields-body">
                  <div class="field-group">
                    <label class="field-label" for="personal_note">Personal note <span class="optional-mark">(optional)</span></label>
                    <textarea class="textarea textarea-sm" id="personal_note" name="personal_note" rows="3"
                      maxlength="{LIMITS['personal_note_max']}"
                      placeholder="e.g., P.S. Coffee is on me next week.">{esc(personal_note)}</textarea>
                    <div class="field-meta">
                      <span class="field-hint">A small postscript shown gently under the message.</span>
                      <span class="char-count" data-count-for="personal_note">{len(personal_note)}/{LIMITS['personal_note_max']}</span>
                    </div>
                    {field_error("personal_note")}
                  </div>

                  <div class="field-group">
                    <label class="field-label" for="final_quote">Final line or quote <span class="optional-mark">(optional)</span></label>
                    <input class="input" id="final_quote" name="final_quote" type="text"
                      maxlength="{LIMITS['final_quote_max']}"
                      placeholder="e.g., Here is to quiet peace and bright new chapters."
                      value="{esc(final_quote)}">
                    <div class="field-meta">
                      <span class="field-hint">Shown softly as the closing line.</span>
                      <span class="char-count" data-count-for="final_quote">{len(final_quote)}/{LIMITS['final_quote_max']}</span>
                    </div>
                    {field_error("final_quote")}
                  </div>
                </div>
              </details>

              <div class="step-nav">
                <span></span>
                <button type="button" class="btn btn-primary" data-next-step="2">Choose a theme</button>
              </div>
            </fieldset>

            <fieldset class="card creator-panel" data-step="2">
              <legend class="sr-only">Step 2: Choose a theme</legend>
              <div class="panel-header">
                <h2 class="panel-title">Pick a look</h2>
                <p class="panel-subtitle">{len(THEMES)} animated themes. Each has its own frame, motion and mood.</p>
              </div>

              <div class="theme-picker-grid">
                {theme_options}
              </div>
              {field_error("template_id")}

              <div class="effects-panel">
                <h3 class="effects-title">Optional touches</h3>
                <label class="toggle-row">
                  <input type="checkbox" name="effect_starlight" value="1" {"checked" if effects["starlight"] else ""}>
                  <span>
                    <strong>Subtle starlight</strong>
                    <small>Quiet stars drifting softly in the background.</small>
                  </span>
                </label>
                <label class="toggle-row">
                  <input type="checkbox" name="effect_reveal_glow" value="1" {"checked" if effects["reveal_glow"] else ""}>
                  <span>
                    <strong>Soft reveal glow</strong>
                    <small>Gentle light halo when the greeting opens.</small>
                  </span>
                </label>
                <label class="toggle-row">
                  <input type="checkbox" name="effect_floating_sparkles" value="1" {"checked" if effects["floating_sparkles"] else ""}>
                  <span>
                    <strong>Restrained sparkles</strong>
                    <small>A few slow celebratory glints during the reveal.</small>
                  </span>
                </label>
                <label class="toggle-row">
                  <input type="checkbox" name="effect_sound_enabled" value="1" {"checked" if effects["sound_enabled"] else ""}>
                  <span>
                    <strong>Offer optional ambient chime</strong>
                    <small>Always off by default. The recipient must tap to turn sound on.</small>
                  </span>
                </label>
              </div>

              <div class="step-nav">
                <button type="button" class="btn btn-secondary" data-prev-step="1">Back</button>
                <button type="button" class="btn btn-primary" data-next-step="3">Review</button>
              </div>
            </fieldset>

            <fieldset class="card creator-panel" data-step="3">
              <legend class="sr-only">Step 3: Review and create</legend>
              <div class="panel-header">
                <h2 class="panel-title">One last look</h2>
                <p class="panel-subtitle">
                  Check the details, then create a private link. Anyone with the link can open the greeting.
                </p>
              </div>

              <dl class="review-list">
                <div><dt>Occasion</dt><dd id="review-occasion">{esc(get_occasion(occasion).label)}</dd></div>
                <div><dt>Recipient</dt><dd id="review-recipient">{esc(recipient_name or "Not set")}</dd></div>
                <div><dt>Theme</dt><dd id="review-theme">{esc(get_theme(template_id).name)}</dd></div>
                <div><dt>From</dt><dd id="review-sender">{esc(sender_name or "Anonymous")}</dd></div>
                <div><dt>Message</dt><dd id="review-message-length">{len(message)} characters</dd></div>
                <div><dt>Ambient chime</dt><dd id="review-sound">{"Offered (off by default)" if effects["sound_enabled"] else "Off"}</dd></div>
              </dl>
              <p class="review-quote" id="review-message-preview">{esc(message or "Your message will appear here.")}</p>

              <div class="privacy-note">
                <strong>Private by link:</strong> No account is required. Names and messages never appear in the URL, and recipient pages ask search engines not to index them.
              </div>

              <div class="step-nav step-nav-final">
                <button type="button" class="btn btn-secondary" data-prev-step="2">Back to theme</button>
                <div class="step-nav-actions">
                  <button type="submit" class="btn btn-secondary" formaction="/preview" formmethod="POST">Full preview</button>
                  <button type="submit" class="btn btn-primary btn-lg" id="create-submit-btn">Create link</button>
                </div>
              </div>
            </fieldset>
          </form>

          <aside class="creator-preview-aside" aria-label="Live greeting preview">
            <div class="preview-sticky" id="preview-sticky">
              <button type="button" class="preview-peek" id="preview-peek-toggle" aria-expanded="false" aria-controls="preview-body">
                <span class="preview-peek-dot" aria-hidden="true"></span>
                <span class="preview-peek-text" id="preview-peek-text">For {esc(recipient_name or "Friend")} &middot; {esc(selected_theme.name)}</span>
                <span class="preview-peek-action" id="preview-peek-action">Preview</span>
              </button>
              <div class="preview-body" id="preview-body">
                <div class="preview-bar">
                  <span class="preview-bar-label">Live preview</span>
                  <button type="button" class="btn btn-tertiary btn-sm" data-preview-mode-toggle>Show opening</button>
                </div>
                <div class="live-preview-stage theme-{esc(template_id)} layout-{esc(selected_theme.layout_style)}" id="live-preview-stage"
                     data-mode="revealed"
                     data-starlight="{"1" if effects["starlight"] else "0"}"
                     data-glow="{"1" if effects["reveal_glow"] else "0"}"
                     data-sparkles="{"1" if effects["floating_sparkles"] else "0"}">
                  <div class="stage-bg" aria-hidden="true">
                    {live_scene_layers}
                    <span class="stage-halo"></span>
                    <span class="stage-sparkles"></span>
                  </div>
                  <div class="stage-card-frame">
                    <div class="stage-opening">
                      <p class="stage-eyebrow">New Year</p>
                      <div class="stage-emblem" aria-hidden="true">{live_emblem_layers}</div>
                      <p class="stage-intro">A little surprise for you, <span id="lp-opening-name">{esc(recipient_name or "Friend")}</span>.</p>
                      <span class="btn btn-primary btn-sm stage-fake-btn">Open surprise</span>
                    </div>
                    <div class="stage-revealed">
                      <p class="stage-eyebrow">Happy New Year</p>
                      <h3 class="stage-headline" id="lp-headline-name">{esc(recipient_name or "Friend")}</h3>
                      <div class="recipient-divider stage-divider" aria-hidden="true"><span class="divider-diamond"></span></div>
                      <p class="stage-message" id="lp-message">{esc(message or "Your thoughtful message will appear right here.")}</p>
                      <p class="stage-note" id="lp-note"{"" if personal_note else " hidden"}>{esc(personal_note)}</p>
                      <p class="stage-sender" id="lp-sender"{"" if sender_name else " hidden"}>— {esc(sender_name)}</p>
                      <p class="stage-quote" id="lp-quote"{"" if final_quote else " hidden"}>{esc(final_quote)}</p>
                    </div>
                  </div>
                </div>
                <p class="preview-footnote">Nothing is saved until you create the link.</p>
                <dl class="preview-facts">
                  <div><dt>For</dt><dd id="fact-recipient">{esc(recipient_name or "Friend")}</dd></div>
                  <div><dt>Theme</dt><dd id="fact-theme">{esc(selected_theme.name)}</dd></div>
                  <div><dt>Sound</dt><dd id="fact-sound">{"Optional chime" if effects["sound_enabled"] else "Off"}</dd></div>
                </dl>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </section>
    """
    return render_document(
        title="Create a greeting — Silkylune",
        description="Personalize a New Year greeting and generate a private shareable link.",
        body_html=body,
        active_path="/create",
        noindex=True,
        page_script_data=page_data_tag,
    )


def render_created_page(
    *,
    base_url: str,
    record: GreetingRecord,
    delete_token: str,
) -> str:
    share_url = build_share_url(base_url, record.code)
    default_share_text = f"I made a little surprise for you: {share_url}"
    whatsapp_url = build_whatsapp_url(default_share_text)

    body = f"""
    <section class="page-section">
      <div class="container narrow-container">
        <div class="card created-card">
          <div class="status-badge status-badge--success">Ready to share</div>
          <h1 class="page-title">Your greeting is ready</h1>
          <p class="page-subtitle">
            Made for <strong>{esc(record.recipient_name)}</strong>. Send this short link privately &mdash; it opens right on their phone.
          </p>

          <div class="share-link-block">
            <label class="field-label" for="share-url-input">Your private greeting link</label>
            <div class="share-link-row">
              <input id="share-url-input" class="input mono-input share-url-input" type="text" readonly value="{esc(share_url)}">
              <button type="button" class="btn btn-primary btn-lg" data-copy-target="#share-url-input" data-copy-message="Link copied.">Copy link</button>
            </div>
          </div>

          <div class="share-actions share-actions--pair">
            <a id="whatsapp-share-btn" class="btn btn-secondary btn-lg"
               href="{esc(whatsapp_url)}" target="_blank" rel="noopener noreferrer">
              Share on WhatsApp
            </a>
            <a class="btn btn-secondary btn-lg" href="/{esc(record.code)}">Preview what they see</a>
            <button type="button" class="btn btn-secondary btn-lg" id="native-share-btn"
              data-share-title="A little surprise for you"
              data-share-url="{esc(share_url)}"
              hidden>
              Share via device
            </button>
          </div>

          <details class="share-message-details">
            <summary>Customize the message that goes with your link</summary>
            <div class="field-group">
              <label class="field-label" for="share-message-input">Share message <span class="optional-mark">(used for WhatsApp and device share)</span></label>
              <textarea id="share-message-input" class="textarea textarea-sm" rows="2"
                data-share-url="{esc(share_url)}"
                maxlength="{LIMITS['share_note_max']}">{esc(default_share_text)}</textarea>
            </div>
          </details>

          <div class="privacy-note">
            <strong>Please note:</strong> Anyone who receives or is forwarded this link can view your greeting. Search engines are instructed not to index it.
          </div>
        </div>

        <details class="key-vault">
          <summary>
            <span class="key-vault-title">Private deletion key (shown once)</span>
            <span class="key-vault-hint">Save it now &mdash; you will need it if you ever want to delete this greeting.</span>
          </summary>
          <div class="key-vault-body">
            <p class="card-text">
              To delete this greeting later, you need the link code <code>{esc(record.code)}</code> and the private key below. It is never included in your share link or WhatsApp message.
            </p>
            <div class="copy-row">
              <input id="delete-token-input" class="input mono-input" type="text" readonly value="{esc(delete_token)}" aria-label="Private deletion key">
              <button type="button" class="btn btn-secondary" data-copy-target="#delete-token-input" data-copy-message="Deletion key copied.">Copy key</button>
            </div>
            <p class="field-hint">
              We store only a one-way hash of this key. You can delete your greeting anytime on the <a href="/manage?code={esc(record.code)}">Manage greeting</a> page.
            </p>
          </div>
        </details>

        <div class="after-actions">
          <a class="btn btn-tertiary" href="/create">Create another greeting</a>
        </div>
      </div>
    </section>
    """
    return render_document(
        title="Your greeting is ready — Silkylune",
        description="Share your private Silkylune greeting link.",
        body_html=body,
        active_path="/create",
        noindex=True,
    )


def render_recipient_experience(
    *,
    record: GreetingRecord,
    is_preview: bool = False,
    auto_open: bool = False,
    back_to_create_url: str = "/create",
) -> str:
    theme = get_theme(record.template_id)
    opening_line = format_opening(record.occasion, record.recipient_name)
    headline = format_headline(record.occasion, record.recipient_name)
    starlight = "1" if record.settings.get("starlight", True) else "0"
    glow = "1" if record.settings.get("reveal_glow", True) else "0"
    sparkles = "1" if record.settings.get("floating_sparkles", False) else "0"
    sound_offered = bool(record.settings.get("sound_enabled", False))

    preview_banner = ""
    if is_preview:
        preview_banner = (
            '<div class="preview-ribbon" role="region" aria-label="Preview notice">'
            '<span>Preview mode — not saved or publicly listed.</span>'
            f'<a class="btn btn-secondary btn-sm" id="preview-back-btn" href="{esc(back_to_create_url)}">Back to creator</a>'
            "</div>"
        )

    sound_control = ""
    if sound_offered:
        sound_control = (
            '<button type="button" class="sound-toggle" id="ambient-sound-btn" '
            'aria-pressed="false" aria-label="Turn ambient chime on">'
            '<span class="sound-icon" aria-hidden="true">&#9835;</span>'
            '<span class="sound-label">Sound off</span>'
            "</button>"
        )

    report_link = (
        f'<a class="recipient-subtle-link" href="/report?code={esc(record.code)}">Report</a>'
        if not is_preview and record.code
        else ""
    )

    open_href = (
        f"?open=1&amp;demo=1&amp;theme={esc(record.template_id)}"
        if is_preview and record.code == "preview"
        else "?open=1"
    )

    body = f"""
    {preview_banner}
    <section class="recipient-shell theme-{esc(theme.id)} layout-{esc(theme.layout_style)}"
             id="recipient-experience"
             data-opened="{"true" if auto_open else "false"}"
             data-starlight="{starlight}"
             data-glow="{glow}"
             data-sparkles="{sparkles}"
             data-animation="{esc(theme.animation_preset)}">
      <div class="recipient-bg" aria-hidden="true">
        {render_theme_scene(theme.id, variant="full")}
        <span class="rec-halo"></span>
        <span class="rec-sparkles"></span>
      </div>

      <div class="recipient-top-bar">
        {render_brand("/", compact=True)}
        {sound_control}
      </div>

      <div class="recipient-stage">
        <div class="recipient-opening" id="recipient-opening">
          <div class="recipient-card-frame opening-frame">
            <p class="recipient-eyebrow">New Year &middot; {esc(theme.name)}</p>
            <div class="recipient-emblem-wrap" aria-hidden="true">
              <div class="recipient-emblem">
                {render_theme_emblem(theme.id)}
              </div>
            </div>
            <h1 class="recipient-intro">{esc(opening_line)}</h1>
            <p class="recipient-hint">Take a quiet second, then tap below.</p>
            <div class="recipient-open-actions">
              <a class="btn btn-primary btn-lg reveal-trigger" id="open-surprise-btn" href="{open_href}">Open surprise</a>
            </div>
          </div>
        </div>

        <article class="recipient-revealed" id="recipient-revealed" aria-live="polite">
          <div class="recipient-card-frame revealed-frame">
            <p class="recipient-eyebrow reveal-seq reveal-seq-1">Happy New Year</p>
            <h2 class="recipient-headline reveal-seq reveal-seq-2">{esc(headline)}</h2>
            <div class="recipient-divider reveal-seq reveal-seq-3" aria-hidden="true">
              <span class="divider-diamond"></span>
            </div>
            <p class="recipient-message reveal-seq reveal-seq-4">{esc(record.message)}</p>
            {f'<p class="recipient-note reveal-seq reveal-seq-5">{esc(record.personal_note)}</p>' if record.personal_note else ""}
            {f'<p class="recipient-sender reveal-seq reveal-seq-5"><span class="sender-dash">—</span> {esc(record.sender_name)}</p>' if record.sender_name else ""}
            {f'<blockquote class="recipient-quote reveal-seq reveal-seq-6">{esc(record.final_quote)}</blockquote>' if record.final_quote else ""}

            <div class="recipient-ending reveal-seq reveal-seq-7">
              <div class="recipient-ending-actions">
                <button type="button" class="btn btn-tertiary btn-quiet" id="replay-surprise-btn" hidden>Replay</button>
                <a class="btn btn-tertiary btn-quiet nojs-replay-link" href="?">Replay</a>
              </div>
              <div class="recipient-footer-mark">
                <span class="recipient-credit">Created with Silkylune</span>
                <a class="recipient-sendback" href="/create">Send one back <span aria-hidden="true">&rarr;</span></a>
                {report_link}
              </div>
            </div>
          </div>
        </article>
      </div>
    </section>
    """
    return render_document(
        title=f"A little surprise for {record.recipient_name} — Silkylune",
        description="Someone made a personalized Silkylune greeting for you.",
        og_title=f"{record.recipient_name}, someone left you a surprise",
        og_description="Open your private animated New Year greeting.",
        body_html=body,
        noindex=True,
        show_chrome=False,
        body_class="is-recipient-page",
        theme_id=theme.id,
        theme_color=theme.bg_hex,
    )


def render_manage_page(
    *,
    code: str = "",
    status_message: Optional[str] = None,
    status_kind: str = "info",
    errors: Optional[Mapping[str, str]] = None,
) -> str:
    errs = dict(errors or {})
    banner = ""
    if status_message:
        cls = "alert-success" if status_kind == "success" else ("alert-danger" if status_kind == "danger" else "alert-info")
        banner = f'<div class="alert {cls}" role="status">{esc(status_message)}</div>'

    body = f"""
    <section class="page-section">
      <div class="container narrow-container">
        <div class="page-intro">
          <p class="eyebrow">Privacy &amp; control</p>
          <h1 class="page-title">Manage or delete a greeting</h1>
          <p class="page-subtitle">
            Enter your greeting code and the private deletion key shown when the greeting was created. Deleting permanently removes the message and personal details.
          </p>
        </div>

        {banner}

        <form class="card stack-form" method="POST" action="/manage" novalidate>
          <div class="field-group">
            <label class="field-label" for="manage_code">Greeting code</label>
            <input class="input mono-input" id="manage_code" name="code" type="text" required
              autocomplete="off" placeholder="e.g., a7Kp2mQx" value="{esc(code)}">
            <span class="field-hint">The short code after <code>silkylune.com/</code>.</span>
            {f'<p class="field-error">{esc(errs["code"])}</p>' if errs.get("code") else ""}
          </div>

          <div class="field-group">
            <label class="field-label" for="delete_token">Private deletion key</label>
            <input class="input mono-input" id="delete_token" name="delete_token" type="password" required
              autocomplete="off" placeholder="Paste the private key shown once after creation">
            {f'<p class="field-error">{esc(errs["delete_token"])}</p>' if errs.get("delete_token") else ""}
          </div>

          <div class="privacy-note">
            Public share codes alone cannot delete a greeting. If you lost your deletion key and need urgent removal for abuse or privacy reasons, please report the link.
          </div>

          <div class="form-actions">
            <button type="submit" class="btn btn-danger">Permanently delete greeting</button>
            <a class="btn btn-secondary" href="/">Cancel</a>
          </div>
        </form>
      </div>
    </section>
    """
    return render_document(
        title="Manage greeting — Silkylune",
        description="Delete your Silkylune greeting using your private deletion key.",
        body_html=body,
        active_path="/manage",
        noindex=True,
    )


def render_report_page(
    *,
    code: str = "",
    status_message: Optional[str] = None,
    status_kind: str = "info",
    errors: Optional[Mapping[str, str]] = None,
) -> str:
    errs = dict(errors or {})
    banner = ""
    if status_message:
        cls = "alert-success" if status_kind == "success" else "alert-danger"
        banner = f'<div class="alert {cls}" role="status">{esc(status_message)}</div>'

    options = "".join(
        f'<option value="{esc(val)}">{esc(label)}</option>'
        for val, label in REPORT_REASONS
    )

    body = f"""
    <section class="page-section">
      <div class="container narrow-container">
        <div class="page-intro">
          <p class="eyebrow">Safety</p>
          <h1 class="page-title">Report a greeting</h1>
          <p class="page-subtitle">
            If a Silkylune greeting contains harassment, spam, or unsafe content, let us know so it can be reviewed.
          </p>
        </div>

        {banner}

        <form class="card stack-form" method="POST" action="/report" novalidate>
          <div class="field-group">
            <label class="field-label" for="report_code">Greeting code</label>
            <input class="input mono-input" id="report_code" name="code" type="text" required
              autocomplete="off" value="{esc(code)}" placeholder="e.g., a7Kp2mQx">
            {f'<p class="field-error">{esc(errs["code"])}</p>' if errs.get("code") else ""}
          </div>

          <div class="field-group">
            <label class="field-label" for="report_reason">Reason</label>
            <select class="input" id="report_reason" name="reason" required>
              <option value="">Choose a reason</option>
              {options}
            </select>
            {f'<p class="field-error">{esc(errs["reason"])}</p>' if errs.get("reason") else ""}
          </div>

          <div class="field-group">
            <label class="field-label" for="report_details">Additional context <span class="optional-mark">(optional)</span></label>
            <textarea class="textarea textarea-sm" id="report_details" name="details" rows="3"
              maxlength="{LIMITS['report_note_max']}"
              placeholder="Share any helpful context for moderation review."></textarea>
            {f'<p class="field-error">{esc(errs["details"])}</p>' if errs.get("details") else ""}
          </div>

          <div class="form-actions">
            <button type="submit" class="btn btn-primary">Submit report</button>
            <a class="btn btn-secondary" href="/">Back home</a>
          </div>
        </form>
      </div>
    </section>
    """
    return render_document(
        title="Report a greeting — Silkylune",
        description="Report abusive or unsafe Silkylune greetings.",
        body_html=body,
        noindex=True,
    )


def render_static_page(slug: str) -> str:
    content_map = {
        "about": (
            "About Silkylune",
            "Thoughtful digital greetings built for real moments.",
            """
            <p>Silkylune was created around a simple idea: ordinary text messages fade fast, and static greeting cards rarely feel personal. Sending someone a thoughtful note should take less than a minute and still feel genuinely special when they open it.</p>
            <h2>Quietly personal</h2>
            <p>Every greeting focuses on the recipient's name and your words, set against a calm celestial design that loads quickly on mobile phones. There are no accounts to create, no public feeds, and no distracting ads.</p>
            <h2>Built to last carefully</h2>
            <p>New Year is our first launch occasion, with an architecture designed to support birthdays, friendships, anniversaries, and everyday notes over time.</p>
            <div class="hero-actions"><a class="btn btn-primary" href="/create">Create a greeting</a><a class="btn btn-secondary" href="/gallery">Explore themes</a></div>
            """,
        ),
        "help": (
            "Help & FAQ",
            "Answers to common questions about creating, sharing, and managing greetings.",
            """
            <h2>Do I need an account to create or view a greeting?</h2>
            <p>No. Both creating and opening a greeting work without signing up or logging in.</p>
            <h2>Who can see my greeting?</h2>
            <p>Greetings are private by link. Anyone who receives or is forwarded the link can open it. We do not list private greetings publicly, and we ask search engines not to list or cache them.</p>
            <h2>How do I delete a greeting I created?</h2>
            <p>After creating a greeting, Silkylune shows a one-time private deletion key. Save that key and visit the <a href="/manage">Manage greeting</a> page with your short code to permanently erase the greeting and its text.</p>
            <h2>Does audio play automatically?</h2>
            <p>Never. If a sender enables the optional ambient chime, it starts muted and only plays when the recipient taps the sound control.</p>
            <h2>What if I prefer less animation?</h2>
            <p>Silkylune automatically respects your device's reduced-motion setting while keeping every message fully readable and interactive.</p>
            <h2>How do I report an abusive greeting?</h2>
            <p>Use the quiet <strong>Report</strong> link at the bottom of a greeting page, or visit <a href="/report">Report a greeting</a>.</p>
            """,
        ),
        "privacy": (
            "Privacy Policy",
            "Minimal data, private-by-link design, and clear deletion controls.",
            """
            <h2>What we store</h2>
            <p>To deliver your greeting, we store the occasion, selected theme, recipient name, optional sender name, message, optional personal note, optional closing line, and visual preferences. We also store a one-way cryptographic hash of the private deletion key and an aggregate open count.</p>
            <h2>What we do not put in URLs</h2>
            <p>Public greeting links contain only a randomly generated opaque code (at least 8 base62 characters). Names, messages, email addresses, and deletion keys are never placed in the public URL.</p>
            <h2>Private by link — not encrypted end-to-end</h2>
            <p>Please avoid putting sensitive secrets, passwords, or private identification numbers in a greeting. Anyone who receives or is forwarded the link may open it.</p>
            <h2>Search indexing</h2>
            <p>Recipient greeting pages send both HTTP <code>X-Robots-Tag: noindex, nofollow</code> headers and HTML <code>noindex</code> meta tags. There is no public directory of user greetings.</p>
            <h2>Retention and deletion</h2>
            <p>You can permanently delete a greeting anytime using your code and private deletion key on the <a href="/manage">Manage greeting</a> page. Deleting clears the recipient name, sender name, message, note, quote, and token hash immediately. Greetings may also expire automatically after the configured retention window.</p>
            <h2>Rate limiting &amp; safety</h2>
            <p>Temporary in-memory rate limits protect creation, link lookup, and reporting from abuse. We do not sell personal data or run invasive cross-site trackers.</p>
            """,
        ),
        "terms": (
            "Terms of Use",
            "Simple, fair guidelines for keeping Silkylune welcoming and safe.",
            """
            <h2>Respectful use</h2>
            <p>Use Silkylune only to send lawful, thoughtful greetings. Do not use the service for harassment, hate speech, threats, impersonation, spam, phishing, or malicious content.</p>
            <h2>Your words</h2>
            <p>You remain responsible for the text you submit. Only submit original writing or words you have permission to share. Silkylune treats all user input strictly as plain text and does not execute HTML, scripts, or custom styles.</p>
            <h2>Moderation and availability</h2>
            <p>Reported greetings may be disabled or permanently removed to protect users. Links are provided as-is and may expire after their retention period or be removed if they violate these terms.</p>
            <h2>No guarantees of absolute secrecy</h2>
            <p>Because anyone with a greeting link can open it, do not treat a greeting URL as confidential storage.</p>
            """,
        ),
    }
    title, subtitle, html_body = content_map[slug]
    body = f"""
    <section class="page-section">
      <div class="container reading-layout">
        <div class="page-intro reading-intro">
          <p class="eyebrow">Silkylune</p>
          <h1 class="page-title">{esc(title)}</h1>
          <p class="page-subtitle">{esc(subtitle)}</p>
        </div>
        <div class="card prose">
          {html_body}
        </div>
      </div>
    </section>
    """
    return render_document(
        title=f"{title} — Silkylune",
        description=subtitle,
        body_html=body,
        active_path=f"/{slug}",
    )


def render_error_page(
    *,
    status_code: int,
    eyebrow: str,
    title: str,
    message: str,
    cta_label: str = "Create a greeting",
    cta_href: str = "/create",
) -> str:
    body = f"""
    <section class="page-section error-section">
      <div class="container narrow-container">
        <div class="card error-card">
          <p class="eyebrow">{esc(eyebrow)}</p>
          <h1 class="page-title">{esc(title)}</h1>
          <p class="page-subtitle">{esc(message)}</p>
          <div class="hero-actions error-actions">
            <a class="btn btn-primary" href="{esc(cta_href)}">{esc(cta_label)}</a>
            <a class="btn btn-secondary" href="/">Go home</a>
          </div>
        </div>
      </div>
    </section>
    """
    return render_document(
        title=f"{title} — Silkylune",
        description=message,
        body_html=body,
        noindex=True,
    )


def render_admin_login(
    *,
    admin_configured: bool,
    error: Optional[str] = None,
) -> str:
    notice = ""
    if not admin_configured:
        notice = """
        <div class="alert alert-info" role="status">
          <strong>Admin access is locked.</strong>
          Set <code>SILKYLUNE_ADMIN_USERNAME</code> and <code>SILKYLUNE_ADMIN_PASSWORD_HASH</code> (or <code>SILKYLUNE_ADMIN_PASSWORD</code>) in your environment to enable sign-in.
        </div>
        """
    err_html = f'<div class="alert alert-danger" role="alert">{esc(error)}</div>' if error else ""

    form_html = ""
    if admin_configured:
        form_html = f"""
        <div class="admin-auth-card card">
          <div class="admin-auth-mark" aria-hidden="true">
            {wordmark_svg(28)}
          </div>
          <div class="admin-auth-head">
            <p class="eyebrow">Administration</p>
            <h1 class="admin-auth-title">Admin sign in</h1>
            <p class="admin-auth-sub">Sign in to review reports, check service health, and moderate greetings.</p>
          </div>
          {err_html}
          <form class="stack-form" method="POST" action="/admin/login">
            <div class="field-group">
              <label class="field-label" for="admin_user">Username</label>
              <input class="input" id="admin_user" name="username" type="text" required autocomplete="username" placeholder="Enter admin username">
            </div>
            <div class="field-group">
              <label class="field-label" for="admin_pass">Password</label>
              <div class="password-wrap">
                <input class="input" id="admin_pass" name="password" type="password" required autocomplete="current-password" placeholder="Enter password">
                <button type="button" class="password-toggle" id="toggle-admin-password" aria-label="Show password" aria-pressed="false">Show</button>
              </div>
            </div>
            <button type="submit" class="btn btn-primary btn-lg btn-block">Sign in to dashboard</button>
          </form>
          <p class="admin-auth-foot">Protected by server-side session &amp; CSRF verification.</p>
        </div>
        """

    body = f"""
    <section class="page-section admin-auth-section celestial-canvas">
      <div class="hero-stars" aria-hidden="true"></div>
      <div class="container admin-auth-wrap">
        {notice}
        {"" if admin_configured else err_html}
        {form_html}
        {"" if admin_configured else '<div class="card error-card"><h1 class="page-title">Admin sign in</h1><p class="page-subtitle">Configure admin credentials in <code>.env</code> to unlock this panel.</p></div>'}
      </div>
    </section>
    """
    return render_document(
        title="Admin sign in — Silkylune",
        description="Protected administration area.",
        body_html=body,
        noindex=True,
    )


def render_admin_dashboard(
    *,
    username: str,
    csrf_token: str,
    stats: Dict[str, int],
    reports: List[Dict[str, Any]],
    audit_logs: List[Dict[str, Any]],
    recent_greetings: Optional[List[Dict[str, Any]]] = None,
    template_summary: Optional[List[Dict[str, Any]]] = None,
    greeting_filter: str = "all",
    report_filter: str = "all",
    lookup_code: str = "",
    lookup_record: Optional[GreetingRecord] = None,
    lookup_attempted: bool = False,
    flash_message: Optional[str] = None,
    flash_kind: str = "info",
    db_healthy: bool = True,
    db_engine: str = "sqlite",
    show_ephemeral_warning: bool = False,
    retention_days: int = 365,
) -> str:
    greetings_list = recent_greetings or []
    templates_list = template_summary or []

    flash_cls = (
        "alert-success" if flash_kind == "success"
        else ("alert-danger" if flash_kind == "danger" else "alert-info")
    )
    flash = f'<div class="alert {flash_cls}" role="status">{esc(flash_message)}</div>' if flash_message else ""

    def status_badge(val: str) -> str:
        safe = esc(val)
        return f'<span class="status-pill status-pill--{safe}">{safe}</span>'

    lookup_html = ""
    if lookup_attempted:
        if lookup_record is None:
            lookup_html = f'<div class="alert alert-danger lookup-alert">No greeting found for code <code>{esc(lookup_code)}</code>.</div>'
        else:
            disable_btn = (
                f'<button type="submit" class="btn btn-secondary btn-sm" name="action" value="disable">Disable</button>'
                if lookup_record.status == "active"
                else ""
            )
            restore_btn = (
                f'<button type="submit" class="btn btn-secondary btn-sm" name="action" value="restore">Restore</button>'
                if lookup_record.status in {"disabled", "expired"}
                else ""
            )
            delete_btn = (
                f'<button type="submit" class="btn btn-danger btn-sm" name="action" value="delete" '
                f'data-confirm="Permanently delete and scrub greeting {esc(lookup_record.code)}? This cannot be undone.">Delete &amp; scrub</button>'
                if lookup_record.status != "deleted"
                else ""
            )
            view_link = (
                f'<a class="btn btn-tertiary btn-sm" href="/{esc(lookup_record.code)}" target="_blank" rel="noopener">Open link &rarr;</a>'
                if lookup_record.status == "active"
                else ""
            )
            lookup_html = f"""
            <div class="lookup-result">
              <div class="lookup-meta">
                <span><strong>Code:</strong> <code>{esc(lookup_record.code)}</code></span>
                <span>{status_badge(lookup_record.status)}</span>
                <span><strong>Theme:</strong> {esc(lookup_record.template_id)}</span>
                <span><strong>Opens:</strong> {lookup_record.open_count}</span>
              </div>
              <p class="field-hint">Created: {esc(lookup_record.created_at)}{f" &middot; Expires: {esc(lookup_record.expires_at)}" if lookup_record.expires_at else ""}</p>
              <form class="inline-form lookup-actions" method="POST" action="/admin/moderate">
                <input type="hidden" name="csrf_token" value="{esc(csrf_token)}">
                <input type="hidden" name="code" value="{esc(lookup_record.code)}">
                <input type="hidden" name="return_code" value="{esc(lookup_record.code)}">
                <input class="input input-sm" type="text" name="note" placeholder="Optional moderation note">
                {disable_btn}
                {restore_btn}
                {delete_btn}
                {view_link}
              </form>
            </div>
            """

    # Recent greetings metadata table (no private message content exposed unnecessarily)
    g_tabs = "".join(
        f'<a class="filter-chip{" is-active" if greeting_filter == st else ""}" '
        f'href="/admin?gstatus={esc(st)}&amp;rstatus={esc(report_filter)}">{esc(st.title())}</a>'
        for st in ("all", "active", "disabled", "expired", "deleted")
    )
    if greetings_list:
        g_rows = "".join(
            f"""
            <tr>
              <td><code>{esc(g['code'])}</code></td>
              <td>{esc(g['template_id'])}</td>
              <td>{status_badge(str(g['status']))}</td>
              <td>{int(g['open_count'])}</td>
              <td><span class="cell-muted">{esc(str(g['created_at'])[:16].replace('T', ' '))}</span></td>
              <td class="table-actions">
                <a class="btn btn-tertiary btn-sm" href="/admin?code={esc(g['code'])}&amp;gstatus={esc(greeting_filter)}&amp;rstatus={esc(report_filter)}">Inspect</a>
                {f'<a class="btn btn-secondary btn-sm" href="/{esc(g["code"])}" target="_blank" rel="noopener">View</a>' if g['status'] == 'active' else ''}
              </td>
            </tr>
            """
            for g in greetings_list
        )
        greetings_table = f"""
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr><th>Code</th><th>Theme</th><th>Status</th><th>Opens</th><th>Created (UTC)</th><th>Actions</th></tr></thead>
            <tbody>{g_rows}</tbody>
          </table>
        </div>
        """
    else:
        greetings_table = '<p class="card-text">No greetings match this filter yet.</p>'

    # Filtered abuse reports table with accurate status-aware buttons
    r_tabs = "".join(
        f'<a class="filter-chip{" is-active" if report_filter == st else ""}" '
        f'href="/admin?gstatus={esc(greeting_filter)}&amp;rstatus={esc(st)}">{esc(st.title())}</a>'
        for st in ("all", "open", "reviewed", "dismissed")
    )
    if reports:
        report_rows_parts = []
        for r in reports:
            g_status = str(r["greeting_status"] or "unknown")
            r_status = str(r["status"])
            actions = []
            if g_status == "active":
                actions.append(
                    f'<form method="POST" action="/admin/moderate">'
                    f'<input type="hidden" name="csrf_token" value="{esc(csrf_token)}">'
                    f'<input type="hidden" name="code" value="{esc(r["greeting_code"])}">'
                    f'<button type="submit" class="btn btn-secondary btn-sm" name="action" value="disable">Disable</button>'
                    f"</form>"
                )
            if g_status != "deleted":
                actions.append(
                    f'<form method="POST" action="/admin/moderate">'
                    f'<input type="hidden" name="csrf_token" value="{esc(csrf_token)}">'
                    f'<input type="hidden" name="code" value="{esc(r["greeting_code"])}">'
                    f'<button type="submit" class="btn btn-danger btn-sm" name="action" value="delete" '
                    f'data-confirm="Permanently delete greeting {esc(r["greeting_code"])}?">Delete</button>'
                    f"</form>"
                )
            if r_status == "open":
                actions.append(
                    f'<form method="POST" action="/admin/reports/dismiss">'
                    f'<input type="hidden" name="csrf_token" value="{esc(csrf_token)}">'
                    f'<input type="hidden" name="report_id" value="{int(r["id"])}">'
                    f'<button type="submit" class="btn btn-tertiary btn-sm">Dismiss</button>'
                    f"</form>"
                )
            action_html = "".join(actions) if actions else '<span class="cell-muted">Resolved</span>'
            report_rows_parts.append(
                f"""
                <tr>
                  <td><code>{esc(r["greeting_code"])}</code><div class="cell-sub">{status_badge(g_status)}</div></td>
                  <td><strong>{esc(r["reason"])}</strong><div class="cell-sub cell-muted">{esc(r["details"] or "No extra notes")}</div></td>
                  <td>{status_badge(r_status)}</td>
                  <td class="table-actions">{action_html}</td>
                </tr>
                """
            )
        reports_table = f"""
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr><th>Code</th><th>Reason</th><th>Report</th><th>Actions</th></tr></thead>
            <tbody>{"".join(report_rows_parts)}</tbody>
          </table>
        </div>
        """
    else:
        reports_table = '<p class="card-text">No abuse reports match this filter.</p>'

    if templates_list:
        tpl_rows = "".join(
            f"""
            <div class="admin-tpl-item">
              <div>
                <strong>{esc(t['name'])}</strong>
                <span class="cell-sub cell-muted">{esc(t['style_group'])}</span>
              </div>
              <span class="badge">{int(t['total_uses'])} used</span>
            </div>
            """
            for t in templates_list
        )
        templates_html = f'<div class="admin-tpl-grid">{tpl_rows}</div>'
    else:
        templates_html = '<p class="card-text">No template usage recorded yet.</p>'

    if audit_logs:
        audit_rows = "".join(
            f"<tr><td class='cell-muted'>{esc(str(a['created_at'])[:16].replace('T', ' '))}</td>"
            f"<td>{esc(a['admin_user'])}</td>"
            f"<td><span class='badge'>{esc(a['action'])}</span></td>"
            f"<td><code>{esc(a['target_code'])}</code></td>"
            f"<td class='cell-muted'>{esc(a['note'])}</td></tr>"
            for a in audit_logs
        )
        audit_table = f"""
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr><th>Time (UTC)</th><th>Admin</th><th>Action</th><th>Target</th><th>Note</th></tr></thead>
            <tbody>{audit_rows}</tbody>
          </table>
        </div>
        """
    else:
        audit_table = '<p class="card-text">No moderation actions recorded yet.</p>'

    engine_label = "PostgreSQL" if db_engine == "postgresql" else "SQLite"
    ephemeral_banner = (
        '<div class="alert alert-danger" role="alert">'
        "<strong>Warning — ephemeral storage detected:</strong> "
        "This production server is using local SQLite without <code>DATABASE_URL</code>. "
        "On hosts like Render Free, every redeploy wipes saved greetings. "
        "Set <code>DATABASE_URL</code> to a PostgreSQL database (Render Postgres or Neon) to keep data permanently, "
        "or set <code>SILKYLUNE_PERSISTENT_DISK=true</code> if you have mounted a persistent disk at <code>/data</code>."
        "</div>"
        if show_ephemeral_warning
        else ""
    )

    body = f"""
    <section class="page-section admin-dashboard-section">
      <div class="container">
        <div class="admin-header">
          <div>
            <p class="eyebrow">Administration</p>
            <h1 class="page-title">Service overview</h1>
            <p class="page-subtitle">
              Signed in as <strong>{esc(username)}</strong> &middot;
              <span class="health-dot {"is-ok" if db_healthy else "is-bad"}" aria-hidden="true"></span>
              {esc(engine_label)} {"healthy" if db_healthy else "error"} &middot;
              Retention: {retention_days} days
            </p>
          </div>
          <div class="admin-header-actions">
            <form method="POST" action="/admin/expire">
              <input type="hidden" name="csrf_token" value="{esc(csrf_token)}">
              <button type="submit" class="btn btn-secondary btn-sm">Run expiry cleanup</button>
            </form>
            <form method="POST" action="/admin/logout">
              <input type="hidden" name="csrf_token" value="{esc(csrf_token)}">
              <button type="submit" class="btn btn-secondary btn-sm">Sign out</button>
            </form>
          </div>
        </div>

        {ephemeral_banner}
        {flash}

        <div class="stats-grid">
          <div class="card stat-card"><span class="stat-label">Total created</span><strong class="stat-value">{stats['total']}</strong></div>
          <div class="card stat-card"><span class="stat-label">Active</span><strong class="stat-value">{stats['active']}</strong></div>
          <div class="card stat-card"><span class="stat-label">Total opens</span><strong class="stat-value">{stats['total_opens']}</strong></div>
          <div class="card stat-card stat-card--alert"><span class="stat-label">Open reports</span><strong class="stat-value">{stats['open_reports']}</strong></div>
          <div class="card stat-card"><span class="stat-label">Disabled / deleted</span><strong class="stat-value">{stats['deleted'] + stats['disabled']}</strong></div>
          <div class="card stat-card"><span class="stat-label">Themes</span><strong class="stat-value">{stats['active_templates']}</strong></div>
        </div>

        <div class="card admin-panel">
          <div class="admin-panel-head">
            <h2 class="card-title">Lookup greeting</h2>
            <span class="cell-muted">Accepts short code or full link</span>
          </div>
          <form class="inline-form" method="GET" action="/admin">
            <input class="input mono-input" type="text" name="code" value="{esc(lookup_code)}" placeholder="e.g., a7Kp2mQx or paste greeting URL">
            <button type="submit" class="btn btn-primary">Look up</button>
          </form>
          {lookup_html}
        </div>

        <div class="card admin-panel">
          <div class="admin-panel-head">
            <h2 class="card-title">Recent greetings</h2>
            <div class="filter-group">{g_tabs}</div>
          </div>
          <p class="field-hint admin-privacy-hint">Shows metadata only — private messages are not listed here.</p>
          {greetings_table}
        </div>

        <div class="card admin-panel">
          <div class="admin-panel-head">
            <h2 class="card-title">Abuse reports</h2>
            <div class="filter-group">{r_tabs}</div>
          </div>
          {reports_table}
        </div>

        <div class="card admin-panel">
          <div class="admin-panel-head">
            <h2 class="card-title">Theme popularity</h2>
          </div>
          {templates_html}
        </div>

        <div class="card admin-panel">
          <div class="admin-panel-head">
            <h2 class="card-title">Moderation audit log</h2>
          </div>
          {audit_table}
        </div>
      </div>
    </section>
    """
    return render_document(
        title="Admin overview — Silkylune",
        description="Moderation and aggregate service metrics.",
        body_html=body,
        noindex=True,
    )
