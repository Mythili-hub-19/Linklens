# ============================================================
# MEMBER 3 — LINKLENS DETECTION ENGINE
# ============================================================

import ipaddress
import re

from urllib.parse import urlparse


# Matches: http(s):// links, www. links, and scheme-less links such as
# bit.ly/abc or paypal-secure-login.xyz/verify (but not e-mail addresses)
_TLDS = (
    "com|net|org|info|biz|xyz|top|click|link|online|site|shop|live|club|"
    "work|support|zip|mov|tk|ml|ga|cf|gq|in|co|io|me|ly|gl|gd|is|us|uk|ru|cn"
)

URL_PATTERN = re.compile(
    r"https?://[^\s<>\"']+"
    r"|www\.[^\s<>\"']+"
    r"|(?<![@\w./-])(?:[a-z0-9-]+\.)+(?:" + _TLDS + r")\b(?:/[^\s<>\"']*)?",
    re.IGNORECASE
)


URGENCY_WORDS = [
    "urgent",
    "immediately",
    "account blocked",
    "suspended",
    "within 24 hours",
    "act now"
]


CREDENTIAL_WORDS = [
    "password",
    "login",
    "verify your account",
    "otp",
    "bank details",
    "account details",
    "confirm your identity"
]


PAYMENT_WORDS = [
    "payment",
    "pay now",
    "transfer money",
    "credit card",
    "upi",
    "refund",
    "billing"
]


PRIZE_WORDS = [
    "you won",
    "free gift",
    "lottery",
    "claim your prize",
    "winner",
    "giveaway"
]


SHORT_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "is.gd",
    "ow.ly",
    "buff.ly"
}


# TLDs that are heavily abused for throw-away phishing sites
SUSPICIOUS_TLDS = {
    "xyz",
    "top",
    "click",
    "zip",
    "mov",
    "tk",
    "ml",
    "ga",
    "cf",
    "gq",
    "work"
}


# FIX (Member 3): match whole words/phrases only.
# The old code used "word in text", so "stupid" matched "upi",
# "hotpot" matched "otp" and harmless text scored High Risk.

def _word_pattern(words):

    return re.compile(
        r"(?<!\w)(?:"
        + "|".join(re.escape(word) for word in words)
        + r")(?!\w)"
    )


URGENCY_PATTERN = _word_pattern(URGENCY_WORDS)

CREDENTIAL_PATTERN = _word_pattern(CREDENTIAL_WORDS)

PAYMENT_PATTERN = _word_pattern(PAYMENT_WORDS)

PRIZE_PATTERN = _word_pattern(PRIZE_WORDS)




# ============================================================
# HELPER FUNCTION
# MEMBER 3
# ============================================================

def add_warning(warnings, message):

    if message not in warnings:

        warnings.append(message)




# ============================================================
# MAIN DETECTION FUNCTION
# MEMBER 3
# ============================================================

def analyze_input(user_input):

    if (
        not isinstance(user_input, str)
        or not user_input.strip()
    ):

        raise ValueError(
            "Input must be a non-empty string."
        )

    text = user_input.strip()

    lowered = text.lower()

    risk_score = 0

    warnings = []

    matched_signals = []

    # --------------------------------------------------------
    # RULE 1 — URGENCY DETECTION
    # --------------------------------------------------------

    if URGENCY_PATTERN.search(lowered):

        risk_score += 15

        add_warning(
            warnings,
            "Urgent or threatening language detected."
        )

        matched_signals.append(
            "urgency_language"
        )

    # --------------------------------------------------------
    # RULE 2 — CREDENTIAL DETECTION
    # --------------------------------------------------------

    if CREDENTIAL_PATTERN.search(lowered):

        risk_score += 25

        add_warning(
            warnings,
            "Possible request for sensitive information."
        )

        matched_signals.append(
            "credential_request"
        )

    # --------------------------------------------------------
    # RULE 3 — PAYMENT DETECTION
    # --------------------------------------------------------

    if PAYMENT_PATTERN.search(lowered):

        risk_score += 20

        add_warning(
            warnings,
            "Financial or payment-related language detected."
        )

        matched_signals.append(
            "payment_language"
        )

    # --------------------------------------------------------
    # RULE 4 — PRIZE DETECTION
    # --------------------------------------------------------

    if PRIZE_PATTERN.search(lowered):

        risk_score += 15

        add_warning(
            warnings,
            "Possible prize or reward scam language detected."
        )

        matched_signals.append(
            "prize_language"
        )

    # --------------------------------------------------------
    # RULE 5 — URL DETECTION
    # --------------------------------------------------------

    found_urls = URL_PATTERN.findall(text)

    normalized_urls = []

    for raw_url in found_urls:

        candidate = raw_url.rstrip(
            ".,!?;:)]}"
        )

        # FIX (Member 3): scheme-less links get "//" (not "http://"),
        # otherwise every www./bare link was wrongly flagged as plain HTTP.
        # FIX (Member 3): malformed URLs such as "http://[abc" used to
        # raise ValueError and crash the whole request with a 500 error.

        if re.match(r"https?://", candidate, re.IGNORECASE):

            parse_target = candidate

        else:

            parse_target = "//" + candidate

        try:

            parsed = urlparse(parse_target)

            hostname = (
                parsed.hostname or ""
            ).lower().rstrip(".")

        except ValueError:

            risk_score += 10

            add_warning(
                warnings,
                "Malformed URL detected."
            )

            matched_signals.append(
                "malformed_url"
            )

            continue

        if not hostname:

            continue

        normalized_urls.append(candidate)

        # IP ADDRESS CHECK
        try:

            ipaddress.ip_address(hostname)

            risk_score += 30

            add_warning(
                warnings,
                "URL uses an IP address instead of a normal domain."
            )

            matched_signals.append(
                "ip_address_host"
            )

        except ValueError:

            pass

        # HTTP CHECK
        if parsed.scheme.lower() == "http":

            risk_score += 10

            add_warning(
                warnings,
                "URL uses an unencrypted HTTP connection."
            )

            matched_signals.append(
                "http_scheme"
            )

        # SHORTENED URL CHECK
        if hostname in SHORT_DOMAINS:

            risk_score += 20

            add_warning(
                warnings,
                "Shortened URL detected. Its final destination is hidden."
            )

            matched_signals.append(
                "shortened_url"
            )

        # UNUSUAL @ SYMBOL
        if "@" in parsed.netloc:

            risk_score += 25

            add_warning(
                warnings,
                "URL contains an unusual @ symbol."
            )

            matched_signals.append(
                "at_symbol_in_url"
            )

        # PUNYCODE CHECK
        if (
            hostname.startswith("xn--")
            or ".xn--" in hostname
        ):

            risk_score += 15

            add_warning(
                warnings,
                "Internationalized or punycode domain detected."
            )

            matched_signals.append(
                "punycode_domain"
            )

        # UNUSUAL DOMAIN STRUCTURE
        if (
            len(hostname) > 45
            or hostname.count("-") >= 4
        ):

            risk_score += 10

            add_warning(
                warnings,
                "Unusually structured domain name detected."
            )

            matched_signals.append(
                "unusual_domain_structure"
            )

        # SUSPICIOUS TOP-LEVEL DOMAIN
        if hostname.rsplit(".", 1)[-1] in SUSPICIOUS_TLDS:

            risk_score += 10

            add_warning(
                warnings,
                "Domain ends with a TLD often abused for phishing."
            )

            matched_signals.append(
                "suspicious_tld"
            )

    # --------------------------------------------------------
    # LIMIT SCORE
    # --------------------------------------------------------

    risk_score = min(
        risk_score,
        100
    )

    # --------------------------------------------------------
    # RISK CLASSIFICATION
    # --------------------------------------------------------

    if risk_score >= 60:

        risk_level = "High Risk"

    elif risk_score >= 30:

        risk_level = "Medium Risk"

    else:

        risk_level = "Low Risk"

    if not warnings:

        warnings.append(
            "No suspicious patterns detected by the current rules."
        )


    # --------------------------------------------------------
    # RETURN STRUCTURED RESULT
    # MEMBER 3
    # --------------------------------------------------------

    return {

        "risk_score": risk_score,

        "risk_level": risk_level,

        "warnings": warnings,

        "matched_signals": sorted(
            set(matched_signals)
        ),

        "detected_urls": normalized_urls,

        "disclaimer": (
            "Heuristic screening only. "
            "A low score does not prove that content is safe."
        )

    }