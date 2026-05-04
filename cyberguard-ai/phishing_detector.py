"""
phishing_detector.py — CyberGuard AI
Heuristic-based phishing URL scanner. Runs entirely offline — no external API calls.
Analyzes a URL against multiple indicators and returns a risk score with detailed flags.
"""

import re
from urllib.parse import urlparse


# ─── Known suspicious TLDs frequently abused in phishing campaigns ───
SUSPICIOUS_TLDS = {
    ".tk", ".ml", ".ga", ".cf", ".gq",     # Free TLDs — heavy phishing abuse
    ".xyz", ".top", ".buzz", ".club",       # Cheap TLDs — common in scam domains
    ".work", ".click", ".link", ".info",    # Low-trust TLDs
    ".online", ".site", ".icu", ".rest",
    ".support", ".zip", ".mov",             # Newer TLDs that can deceive users
}

# ─── Legitimate brand names that phishers commonly impersonate ───
BRAND_NAMES = [
    "paypal", "apple", "google", "microsoft", "amazon", "netflix",
    "facebook", "instagram", "twitter", "linkedin", "bank", "chase",
    "wellsfargo", "citibank", "dropbox", "icloud", "outlook", "yahoo",
    "whatsapp", "telegram", "coinbase", "binance", "metamask",
    "blockchain", "security", "verify", "update", "login", "signin",
    "account", "secure", "support", "helpdesk", "admin",
]

# ─── Shortener domains — often used to hide the real destination ───
SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly",
    "is.gd", "buff.ly", "rebrand.ly", "bl.ink", "short.io",
}


def scan_url(url: str) -> dict:
    """
    Analyze a URL for phishing indicators using heuristic rules.

    Args:
        url: The URL string to analyze.

    Returns:
        A dict containing:
            - risk_score  (int, 0–100)
            - risk_level  (str: "Safe" / "Suspicious" / "Likely Phishing")
            - flags       (list[str]: human-readable reasons for the score)
    """
    flags = []
    score = 0

    # ── Normalize: add scheme if missing so urlparse works correctly ──
    normalized = url.strip()
    if not normalized.startswith(("http://", "https://")):
        normalized = "http://" + normalized

    try:
        parsed = urlparse(normalized)
    except Exception:
        return {
            "risk_score": 100,
            "risk_level": "Likely Phishing",
            "flags": ["❌ URL could not be parsed — malformed structure"],
        }

    hostname = parsed.hostname or ""
    path = parsed.path or ""
    full_url = normalized.lower()

    # ─────────────────────────────────────────────
    # 1. HTTPS check
    # ─────────────────────────────────────────────
    if parsed.scheme != "https":
        flags.append("🔓 HTTPS is missing — connection is not encrypted")
        score += 10

    # ─────────────────────────────────────────────
    # 2. IP address instead of domain name
    # ─────────────────────────────────────────────
    ip_pattern = re.compile(
        r"^(\d{1,3}\.){3}\d{1,3}$"          # IPv4
        r"|^\[?[0-9a-fA-F:]+\]?$"            # IPv6
    )
    if ip_pattern.match(hostname):
        flags.append("🚨 Uses an IP address instead of a domain name")
        score += 25

    # ─────────────────────────────────────────────
    # 3. Suspicious TLD
    # ─────────────────────────────────────────────
    for tld in SUSPICIOUS_TLDS:
        if hostname.endswith(tld):
            flags.append(f"⚠️ Suspicious top-level domain detected: {tld}")
            score += 15
            break

    # ─────────────────────────────────────────────
    # 4. Excessive URL length (> 75 chars is suspicious)
    # ─────────────────────────────────────────────
    if len(full_url) > 75:
        flags.append(f"📏 URL is unusually long ({len(full_url)} characters)")
        score += 10

    # ─────────────────────────────────────────────
    # 5. Contains '@' symbol (used to trick browsers)
    # ─────────────────────────────────────────────
    if "@" in full_url:
        flags.append("🪤 Contains '@' symbol — can be used to mislead the browser")
        score += 20

    # ─────────────────────────────────────────────
    # 6. Multiple subdomains (3+ dots in hostname)
    # ─────────────────────────────────────────────
    if hostname.count(".") >= 3:
        flags.append(f"🌐 Excessive subdomains detected ({hostname.count('.')} levels)")
        score += 15

    # ─────────────────────────────────────────────
    # 7. Lookalike / brand impersonation
    # ─────────────────────────────────────────────
    for brand in BRAND_NAMES:
        # Check if the brand appears in the hostname but isn't the actual domain
        if brand in hostname:
            # Exclude the real domain (e.g., "google" in "google.com" is fine)
            legit = f"{brand}.com"
            legit_alt = f"{brand}.org"
            legit_alt2 = f"{brand}.net"
            if hostname not in (legit, legit_alt, legit_alt2, f"www.{legit}", f"www.{legit_alt}"):
                flags.append(f"🎭 Possible brand impersonation detected: '{brand}' in domain")
                score += 20
                break

    # ─────────────────────────────────────────────
    # 8. Contains suspicious keywords in path
    # ─────────────────────────────────────────────
    suspicious_path_keywords = [
        "login", "signin", "verify", "update", "secure",
        "account", "confirm", "banking", "password", "credential",
        "wallet", "suspend",
    ]
    path_lower = path.lower()
    found_keywords = [kw for kw in suspicious_path_keywords if kw in path_lower]
    if found_keywords:
        flags.append(f"🔎 Suspicious path keywords: {', '.join(found_keywords)}")
        score += 10

    # ─────────────────────────────────────────────
    # 9. Hyphen abuse in domain (common in phishing)
    # ─────────────────────────────────────────────
    if hostname.count("-") >= 3:
        flags.append("➖ Excessive hyphens in domain — common phishing tactic")
        score += 10

    # ─────────────────────────────────────────────
    # 10. URL shortener detected
    # ─────────────────────────────────────────────
    for shortener in SHORTENER_DOMAINS:
        if hostname == shortener or hostname.endswith("." + shortener):
            flags.append(f"🔗 URL shortener detected ({shortener}) — real destination hidden")
            score += 15
            break

    # ─────────────────────────────────────────────
    # 11. Data URI or JavaScript in URL
    # ─────────────────────────────────────────────
    if full_url.startswith("data:") or "javascript:" in full_url:
        flags.append("💀 Data URI or JavaScript detected — highly suspicious")
        score += 30

    # ─────────────────────────────────────────────
    # 12. Encoded characters / obfuscation
    # ─────────────────────────────────────────────
    encoded_count = full_url.count("%")
    if encoded_count >= 3:
        flags.append(f"🔢 Heavy URL encoding detected ({encoded_count} encoded chars) — possible obfuscation")
        score += 10

    # ── Cap the score at 100 ──
    score = min(score, 100)

    # ── Determine risk level ──
    if score <= 20:
        risk_level = "✅ Safe"
    elif score <= 50:
        risk_level = "⚠️ Suspicious"
    else:
        risk_level = "🚨 Likely Phishing"

    # ── If no flags were raised, add an all-clear message ──
    if not flags:
        flags.append("✅ No phishing indicators detected")

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "flags": flags,
    }
