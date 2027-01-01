"""Deterministic email normalization following the D-011 specification.

This module must remain the single normalization path used by registration,
account updates, uniqueness checks, and login lookups.
"""

import unicodedata

import idna

_ATEXT = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%&'*+-/=?^_`{|}~"
)
_ASCII_TRIM = " \t\n\r"


class EmailNormalizationError(ValueError):
    """Raised when an email address cannot be canonically normalized."""


def normalize_email(value: object) -> str:
    """Return the canonical lowercase ASCII email form or raise."""

    if not isinstance(value, str):
        raise EmailNormalizationError("Email must be a string")

    trimmed = value.strip(_ASCII_TRIM)
    if not trimmed:
        raise EmailNormalizationError("Email is empty")

    try:
        trimmed_octet_length = len(trimmed.encode("utf-8"))
    except UnicodeEncodeError as exc:
        raise EmailNormalizationError("Email is not valid Unicode text") from exc
    if trimmed_octet_length > 320:
        raise EmailNormalizationError("Email input is too long")

    for character in trimmed:
        codepoint = ord(character)
        if codepoint == 0 or codepoint < 0x20 or 0x7F <= codepoint <= 0x9F:
            raise EmailNormalizationError("Email contains control characters")
        if character.isspace():
            raise EmailNormalizationError("Email contains whitespace")

    normalized = unicodedata.normalize("NFC", trimmed)
    if normalized.count("@") != 1:
        raise EmailNormalizationError("Email must contain exactly one @")

    local_part, domain_part = normalized.split("@")
    if not local_part or not domain_part:
        raise EmailNormalizationError("Email local part and domain are required")

    if local_part.startswith(".") or local_part.endswith(".") or ".." in local_part:
        raise EmailNormalizationError("Invalid dots in email local part")

    if not local_part.isascii():
        raise EmailNormalizationError("Unicode local parts are not supported")

    canonical_local_chars: list[str] = []
    for character in local_part:
        if character == ".":
            canonical_local_chars.append(character)
            continue
        if character not in _ATEXT:
            raise EmailNormalizationError("Invalid email local part character")
        if "A" <= character <= "Z":
            character = character.lower()
        canonical_local_chars.append(character)
    canonical_local = "".join(canonical_local_chars)
    if not 1 <= len(canonical_local) <= 64:
        raise EmailNormalizationError("Email local part length is invalid")

    if domain_part.startswith(".") or domain_part.endswith(".") or ".." in domain_part:
        raise EmailNormalizationError("Invalid dots in email domain")

    labels = domain_part.split(".")
    if len(labels) < 2:
        raise EmailNormalizationError("Email domain must have at least two labels")

    canonical_labels: list[str] = []
    for label in labels:
        if not label:
            raise EmailNormalizationError("Email domain contains an empty label")
        if label.startswith("-") or label.endswith("-"):
            raise EmailNormalizationError("Email label has an invalid hyphen")

        try:
            encoded_label = idna.encode(
                label,
                uts46=True,
                transitional=False,
                strict=True,
            ).decode("ascii")
        except (idna.IDNAError, UnicodeError) as exc:
            raise EmailNormalizationError("Invalid email domain label") from exc

        encoded_label = encoded_label.lower()
        if not encoded_label or "." in encoded_label:
            raise EmailNormalizationError("Invalid email domain label")
        if len(encoded_label.encode("ascii")) > 63:
            raise EmailNormalizationError("Email domain label is too long")
        if encoded_label.startswith("-") or encoded_label.endswith("-"):
            raise EmailNormalizationError("Email label has an invalid hyphen")
        canonical_labels.append(encoded_label)

    canonical_domain = ".".join(canonical_labels)
    if not 1 <= len(canonical_domain.encode("ascii")) <= 253:
        raise EmailNormalizationError("Email domain length is invalid")

    wire_length = sum(len(label) + 1 for label in canonical_labels) + 1
    if wire_length > 255:
        raise EmailNormalizationError("Email domain wire length is invalid")

    canonical = f"{canonical_local}@{canonical_domain}"
    if len(canonical.encode("ascii")) > 254:
        raise EmailNormalizationError("Email address is too long")
    return canonical
