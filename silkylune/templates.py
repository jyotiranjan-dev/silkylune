"""Safe HTML layout and reusable server-side UI components for Silkylune."""

from __future__ import annotations

import html
from typing import Optional

from .catalog import Theme
from .theme_art import render_theme_scene


def esc(value: object) -> str:
    """Escape any value for safe HTML text and attribute rendering."""
    return html.escape("" if value is None else str(value), quote=True)


def wordmark_svg(size: int = 20) -> str:
    """Minimal crescent + star emblem matching DESIGN.md brand direction."""
    return (
        f'<svg class="brand-mark" width="{size}" height="{size}" viewBox="0 0 24 24" '
        'fill="none" aria-hidden="true" focusable="false">'
        '<path d="M15.6 3.5a8.6 8.6 0 1 0 4.9 14.3A7.2 7.2 0 0 1 15.6 3.5Z" '
        'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M17.2 5.4v2.6M15.9 6.7h2.6" stroke="#D6B779" stroke-width="1.4" stroke-linecap="round"/>'
        "</svg>"
    )


def render_brand(href: str = "/", compact: bool = False) -> str:
    cls = "brand brand--compact" if compact else "brand"
    return (
        f'<a class="{cls}" href="{esc(href)}" aria-label="Silkylune home">'
        f"{wordmark_svg(18 if compact else 21)}"
        '<span class="brand-wordmark">Silkylune</span>'
        "</a>"
    )


def render_theme_card(theme: Theme, *, sample_name: str = "Maya", heading_level: str = "h3") -> str:
    """Single theme card component shared by the homepage and the gallery."""
    level = heading_level if heading_level in {"h2", "h3"} else "h3"
    return f"""
        <article class="card theme-gallery-card">
          {render_theme_thumb(theme, sample_name=sample_name)}
          <div class="theme-gallery-body">
            <div class="theme-gallery-heading">
              <{level} class="theme-card-title">{esc(theme.name)}</{level}>
              <span class="badge badge--group">{esc(theme.style_group)}</span>
            </div>
            <p class="theme-card-mood">{esc(theme.mood)}</p>
            <p class="theme-card-desc">{esc(theme.description)}</p>
            <div class="theme-card-actions">
              <a class="btn btn-primary btn-sm" href="/create?theme={esc(theme.id)}">Use this theme</a>
              <a class="btn btn-tertiary btn-sm" href="/preview?demo=1&amp;theme={esc(theme.id)}">Preview</a>
            </div>
          </div>
        </article>
        """


def render_header(active_path: str = "/") -> str:
    nav_items = [
        ("/gallery", "Explore"),
        ("/#how-it-works", "How it works"),
        ("/about", "About"),
    ]
    desktop_links = "".join(
        f'<a class="nav-link{" is-active" if active_path == href else ""}" href="{esc(href)}">{esc(label)}</a>'
        for href, label in nav_items
    )
    mobile_links = "".join(
        f'<a class="mobile-nav-link" href="{esc(href)}">{esc(label)}</a>'
        for href, label in nav_items
    )
    # The creator (and its success screen) already has the primary action, so the
    # header swaps its CTA for the thing a creator actually needs there.
    if active_path == "/create":
        header_action = '<a class="header-quiet-link" href="/manage">Manage greeting</a>'
    else:
        header_action = '<a class="btn btn-primary btn-sm" href="/create">Create a greeting</a>'
    return f"""
    <header class="site-header">
      <div class="container header-inner">
        {render_brand("/")}
        <nav class="site-nav" aria-label="Main navigation">
          {desktop_links}
        </nav>
        <div class="header-actions">
          {header_action}
          <details class="mobile-menu">
            <summary class="mobile-menu-toggle" aria-label="Open menu">
              <span class="menu-lines" aria-hidden="true"></span>
            </summary>
            <nav class="mobile-menu-panel" aria-label="Mobile navigation">
              {mobile_links}
              <a class="mobile-nav-link" href="/manage">Manage greeting</a>
              <a class="btn btn-primary btn-block" href="/create">Create a greeting</a>
            </nav>
          </details>
        </div>
      </div>
    </header>
    """


def render_footer() -> str:
    return f"""
    <footer class="site-footer">
      <div class="container footer-inner">
        <div class="footer-brand">
          {render_brand("/", compact=True)}
          <p class="footer-tagline">Make someone's moment unforgettable.</p>
        </div>
        <nav class="footer-links" aria-label="Footer navigation">
          <a href="/about">About</a>
          <a href="/help">Help</a>
          <a href="/privacy">Privacy</a>
          <a href="/terms">Terms</a>
          <a href="/manage">Manage greeting</a>
        </nav>
        <p class="footer-meta">Private by link &middot; No account required</p>
      </div>
    </footer>
    """


def render_theme_thumb(theme: Theme, sample_name: str = "Aria", size: str = "card") -> str:
    """Render a real animated visual preview thumbnail tailored to each theme's unique art style."""
    motion_pill = (
        f'<span class="thumb-motion-pill">{esc(theme.motion_label)}</span>'
        if size == "card"
        else ""
    )
    return (
        f'<div class="theme-thumb theme-thumb--{esc(size)} theme-{esc(theme.id)} layout-{esc(theme.layout_style)}" aria-hidden="true">'
        f'{render_theme_scene(theme.id, variant="thumb")}'
        f"{motion_pill}"
        '<div class="thumb-copy">'
        '<span class="thumb-eyebrow">New Year</span>'
        f'<span class="thumb-title">{esc(sample_name)}</span>'
        '<span class="thumb-rule"></span>'
        "</div>"
        "</div>"
    )


def render_document(
    *,
    title: str,
    description: str,
    body_html: str,
    active_path: str = "/",
    noindex: bool = False,
    body_class: str = "",
    show_chrome: bool = True,
    theme_id: Optional[str] = None,
    theme_color: str = "#0B0C14",
    page_script_data: Optional[str] = None,
    og_title: Optional[str] = None,
    og_description: Optional[str] = None,
) -> str:
    share_title = og_title or title
    share_description = og_description or description
    robots_tag = (
        '<meta name="robots" content="noindex, nofollow, noarchive">'
        if noindex
        else '<meta name="robots" content="index, follow">'
    )
    referrer_tag = (
        '<meta name="referrer" content="no-referrer">'
        if noindex
        else '<meta name="referrer" content="strict-origin-when-cross-origin">'
    )
    classes = ["page-body"]
    if body_class:
        classes.append(body_class)
    if theme_id:
        classes.append(f"theme-{theme_id}")
    class_attr = " ".join(classes)

    header_html = render_header(active_path) if show_chrome else ""
    footer_html = render_footer() if show_chrome else ""
    skip_target = "#main-content"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  {robots_tag}
  {referrer_tag}
  <meta property="og:site_name" content="Silkylune">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(share_title)}">
  <meta property="og:description" content="{esc(share_description)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{esc(share_title)}">
  <meta name="twitter:description" content="{esc(share_description)}">
  <meta name="theme-color" content="{esc(theme_color)}">
  <link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&family=DM+Serif+Display:ital@0;1&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/static/styles.css?v=7">
  {page_script_data or ""}
</head>
<body class="{esc(class_attr)}">
  <a class="skip-link" href="{skip_target}">Skip to content</a>
  {header_html}
  <main id="main-content" class="site-main">
    {body_html}
  </main>
  {footer_html}
  <div id="sr-announcer" class="sr-only" aria-live="polite" aria-atomic="true"></div>
  <div id="toast" class="toast" role="status" aria-live="polite" hidden></div>
  <script src="/static/app.js?v=7" defer></script>
</body>
</html>
"""
