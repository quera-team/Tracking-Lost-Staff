"""Deterministic D-011 email normalization tests."""

import pytest

from app.modules.auth.email_normalization import (
    EmailNormalizationError,
    normalize_email,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("User@Example.COM", "user@example.com"),
        (" \t\n\rUser@Example.COM\r\n ", "user@example.com"),
        ("first.last+tag@example.co.uk", "first.last+tag@example.co.uk"),
        ("user@münchen.de", "user@xn--mnchen-3ya.de"),
        ("user@bücher.de", "user@xn--bcher-kva.de"),
        ("user@faß.de", "user@xn--fa-hia.de"),
        ("user@xn--mnchen-3ya.de", "user@xn--mnchen-3ya.de"),
        ("user@XN--MNCHEN-3YA.DE", "user@xn--mnchen-3ya.de"),
        ("user@e\u0301.com", "user@xn--9ca.com"),
        ("user@é.com", "user@xn--9ca.com"),
    ],
)
def test_normalize_email_canonical_forms(raw: str, expected: str) -> None:
    canonical = normalize_email(raw)
    assert canonical == expected
    assert normalize_email(canonical) == canonical


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "   \t\r\n",
        None,
        123,
        b"user@example.com",
        ["user@example.com"],
        "user",
        "@example.com",
        "user@",
        "a@@example.com",
        "a@b@example.com",
        "user@localhost",
        "user@example",
        "user@example.com.",
        "user@.example.com",
        "user@example..com",
        ".user@example.com",
        "user.@example.com",
        "us..er@example.com",
        "user@-example.com",
        "user@example-.com",
        "user@exa_mple.com",
        "user@exa mple.com",
        " user @example.com",
        "user\u00a0@example.com",
        "user@exam\u00a0ple.com",
        "user\x00@example.com",
        "\ud800@example.com",
        "user\x1f@example.com",
        "user@exam\x7fple.com",
        "user@exam\u0085ple.com",
        "Name <user@example.com>",
        '"user"@example.com',
        "(comment)user@example.com",
        "user@[127.0.0.1]",
        "üser@example.com",
        "user@xn--a",
        "user@xn--",
        "user@ab--cd",
        "user@a\u3002b.com",
        "user@a\uff0eb.com",
    ],
)
def test_normalize_email_rejects_invalid_input(raw: object) -> None:
    with pytest.raises(EmailNormalizationError):
        normalize_email(raw)


def test_local_part_octet_bounds() -> None:
    assert normalize_email("a" * 64 + "@example.com") == "a" * 64 + "@example.com"
    with pytest.raises(EmailNormalizationError):
        normalize_email("a" * 65 + "@example.com")


def test_label_octet_bounds() -> None:
    label_63 = "a" * 63
    assert normalize_email(f"user@{label_63}.com") == f"user@{label_63}.com"
    with pytest.raises(EmailNormalizationError):
        normalize_email(f"user@{'a' * 64}.com")


def test_domain_text_and_wire_length_bounds() -> None:
    # Four labels of 63, 63, 63, 60 bytes plus three dots = 252 ASCII bytes.
    domain_252 = ".".join(["a" * 63, "a" * 63, "a" * 63, "a" * 60])
    assert len(domain_252.encode("ascii")) == 252
    canonical = normalize_email(f"a@{domain_252}")
    assert canonical == f"a@{domain_252}"
    assert len(canonical.encode("ascii")) == 254

    # A 253-byte textual domain plus a local part and @ exceeds the
    # 254-byte complete-address limit.
    domain_253 = ".".join(["a" * 63, "a" * 63, "a" * 63, "a" * 61])
    assert len(domain_253.encode("ascii")) == 253
    with pytest.raises(EmailNormalizationError):
        normalize_email(f"a@{domain_253}")


def test_trimmed_utf8_octet_guard() -> None:
    with pytest.raises(EmailNormalizationError):
        normalize_email("a" * 321)
    with pytest.raises(EmailNormalizationError):
        normalize_email("ü" * 161 + "@example.com")
