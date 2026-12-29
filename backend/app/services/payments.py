"""Stable identifiers for simulated transfers. Never initiate bank operations."""
import re
import unicodedata


def _words(value: str | None) -> list[str]:
    normalized = unicodedata.normalize("NFD", (value or "").upper().replace("Đ", "D"))
    ascii_text = "".join(c for c in normalized if not unicodedata.combining(c))
    return re.findall("[A-Z0-9]+", ascii_text)


def transfer_reference(booking_id: int, sport: str | None = None,
                       district: str | None = None, player: str | None = None) -> str:
    sport_code = "".join(w[0] for w in _words(sport))[:10] or "TT"
    area_code = "".join(w[0] for w in _words(district))[:10] or "NA"
    name = "".join(_words(player)) or "PLAYER"
    prefix = f"{sport_code}-{area_code}-"
    suffix = f"-{booking_id:04d}"
    return prefix + name[:100 - len(prefix) - len(suffix)] + suffix
