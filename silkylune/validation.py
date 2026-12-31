"""Strict server-side input validation and normalization for Silkylune."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, Mapping

from .catalog import (
    ACTIVE_OCCASION_IDS,
    ALLOWED_EFFECT_KEYS,
    DEFAULT_EFFECTS,
    LIMITS,
    REPORT_REASON_IDS,
    THEME_IDS,
)

# Strip non-printable ASCII control chars except newline and tab.
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_SINGLE_LINE_WS_RE = re.compile(r"\s+")
_EXCESS_NEWLINES_RE = re.compile(r"\n{3,}")


def clean_single_line(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = _CONTROL_RE.sub("", text)
    text = text.replace("\r", " ").replace("\n", " ").replace("\t", " ")
    text = _SINGLE_LINE_WS_RE.sub(" ", text)
    return text.strip()


def clean_multiline(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CONTROL_RE.sub("", text)
    text = _EXCESS_NEWLINES_RE.sub("\n\n", text)
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip()


def _parse_bool_flag(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off", ""}:
            return False
    return default


@dataclass(frozen=True)
class GreetingInput:
    occasion: str
    template_id: str
    recipient_name: str
    sender_name: str
    message: str
    personal_note: str
    final_quote: str
    settings: Dict[str, bool] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidationResult:
    data: GreetingInput | None
    errors: Dict[str, str]

    @property
    def ok(self) -> bool:
        return self.data is not None and not self.errors


def validate_greeting_input(raw: Mapping[str, Any]) -> ValidationResult:
    """Validate and normalize greeting payload from either HTML form or JSON API."""
    errors: Dict[str, str] = {}

    occasion = clean_single_line(raw.get("occasion", "new-year")).lower() or "new-year"
    if occasion not in ACTIVE_OCCASION_IDS:
        errors["occasion"] = "Please choose an available occasion. New Year is open for creation."

    template_id = clean_single_line(raw.get("template_id", "midnight-galaxy")).lower() or "midnight-galaxy"
    if template_id not in THEME_IDS:
        errors["template_id"] = "Please select one of the approved Silkylune themes."

    recipient_name = clean_single_line(raw.get("recipient_name", ""))
    if len(recipient_name) < LIMITS["recipient_name_min"]:
        errors["recipient_name"] = "Please enter a recipient name."
    elif len(recipient_name) > LIMITS["recipient_name_max"]:
        errors["recipient_name"] = f"Recipient name must be {LIMITS['recipient_name_max']} characters or fewer."

    sender_name = clean_single_line(raw.get("sender_name", ""))
    if len(sender_name) > LIMITS["sender_name_max"]:
        errors["sender_name"] = f"Sender name must be {LIMITS['sender_name_max']} characters or fewer."

    message = clean_multiline(raw.get("message", ""))
    if len(message) < LIMITS["message_min"]:
        errors["message"] = "Please choose a prewritten message or write your own."
    elif len(message) > LIMITS["message_max"]:
        errors["message"] = f"Main message must be {LIMITS['message_max']} characters or fewer."

    personal_note = clean_multiline(raw.get("personal_note", ""))
    if len(personal_note) > LIMITS["personal_note_max"]:
        errors["personal_note"] = f"Personal note must be {LIMITS['personal_note_max']} characters or fewer."

    final_quote = clean_single_line(raw.get("final_quote", ""))
    if len(final_quote) > LIMITS["final_quote_max"]:
        errors["final_quote"] = f"Final quote must be {LIMITS['final_quote_max']} characters or fewer."

    # Allowlisted visual settings only — never accept arbitrary CSS/JS/HTML.
    raw_settings = raw.get("settings")
    settings: Dict[str, bool] = {}
    if isinstance(raw_settings, Mapping):
        for key in ALLOWED_EFFECT_KEYS:
            settings[key] = _parse_bool_flag(raw_settings.get(key), DEFAULT_EFFECTS[key])
    else:
        for key in ALLOWED_EFFECT_KEYS:
            form_key = f"effect_{key}" if f"effect_{key}" in raw else key
            if form_key in raw:
                settings[key] = _parse_bool_flag(raw.get(form_key), False)
            else:
                # For HTML forms, unchecked checkboxes omit the key completely.
                if raw.get("_form_submitted"):
                    settings[key] = False
                else:
                    settings[key] = DEFAULT_EFFECTS[key]

    if errors:
        return ValidationResult(data=None, errors=errors)

    return ValidationResult(
        data=GreetingInput(
            occasion=occasion,
            template_id=template_id,
            recipient_name=recipient_name,
            sender_name=sender_name,
            message=message,
            personal_note=personal_note,
            final_quote=final_quote,
            settings=settings,
        ),
        errors={},
    )


def validate_report_input(raw: Mapping[str, Any]) -> tuple[str | None, str | None, Dict[str, str]]:
    """Validate abuse report payload."""
    errors: Dict[str, str] = {}
    reason = clean_single_line(raw.get("reason", "")).lower()
    if reason not in REPORT_REASON_IDS:
        errors["reason"] = "Please select a reason for reporting this greeting."
    details = clean_multiline(raw.get("details", ""))
    if len(details) > LIMITS["report_note_max"]:
        errors["details"] = f"Details must be {LIMITS['report_note_max']} characters or fewer."
    if errors:
        return None, None, errors
    return reason, details, {}
