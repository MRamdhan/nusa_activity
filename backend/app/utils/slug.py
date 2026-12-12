import re
import unicodedata


def generate_slug(
    value: str,
    max_length: int = 120,
) -> str:

    normalized = unicodedata.normalize(
        "NFKD",
        value,
    )

    normalized = (
        normalized
        .encode("ascii", "ignore")
        .decode("ascii")
    )

    normalized = normalized.lower()

    normalized = re.sub(
        r"[^a-z0-9]+",
        "-",
        normalized,
    )

    normalized = normalized.strip("-")

    normalized = normalized[:max_length]

    return normalized.rstrip("-")