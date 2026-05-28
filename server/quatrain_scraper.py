"""
quatrain_scraper.py
Fetches the Old French, Modern English, and Interpretation sections
from https://quatrains.netlify.app for a given Nostradamus reference.

Supported formats (case-insensitive):
    C3Q26 / c3q26 / C3Q026  →  https://quatrains.netlify.app/c3/q026/
"""
from __future__ import annotations

import re
import urllib.request
from dataclasses import dataclass

try:
    from bs4 import BeautifulSoup
except ImportError as exc:
    raise ImportError(
        "beautifulsoup4 is required for the quatrain scraper. "
        "Run: pip install beautifulsoup4"
    ) from exc


BASE_URL = "https://quatrains.netlify.app"


@dataclass
class QuatrainData:
    reference: str          # e.g. "C3Q26"
    url: str
    old_french: str
    modern_english: str
    interpretation: str

    def as_prompt_block(self) -> str:
        return (
            f"Nostradamus Quatrain: {self.reference}\n\n"
            f"## Old French (1568)\n{self.old_french}\n\n"
            f"## Modern English\n{self.modern_english}\n\n"
            f"## Interpretation\n{self.interpretation}"
        )


def _parse_reference(ref: str) -> tuple[str, str]:
    """
    Parse a reference like 'C3Q26' or 'c3q026' into ('c3', 'q026').
    Returns the century slug and quatrain slug for the URL.
    """
    ref = ref.strip().upper()
    m = re.match(r"C(\d+)Q(\d+)", ref)
    if not m:
        raise ValueError(
            f"Invalid quatrain reference '{ref}'. "
            "Expected format: C<century>Q<quatrain>, e.g. C3Q26"
        )
    century = int(m.group(1))
    quatrain = int(m.group(2))
    return f"c{century}", f"q{quatrain:03d}"


def _get_section_text(soup: "BeautifulSoup", heading_keyword: str) -> str:
    """Find an h2 whose text contains heading_keyword, return the next sibling's text."""
    h2 = soup.find(
        lambda tag: tag.name == "h2" and heading_keyword.lower() in tag.get_text().lower()
    )
    if not h2:
        return ""
    sibling = h2.find_next_sibling()
    return sibling.get_text(separator="\n").strip() if sibling else ""


def fetch_quatrain(reference: str) -> QuatrainData:
    """
    Fetch and parse a quatrain page from quatrains.netlify.app.

    Args:
        reference: e.g. "C3Q26", "c3q26", "C3Q026"

    Returns:
        QuatrainData with old_french, modern_english, interpretation fields.

    Raises:
        ValueError: if the reference format is invalid.
        urllib.error.URLError: if the network request fails.
        RuntimeError: if expected sections are missing on the page.
    """
    century_slug, quatrain_slug = _parse_reference(reference)
    url = f"{BASE_URL}/{century_slug}/{quatrain_slug}/"

    req = urllib.request.Request(url, headers={"User-Agent": "CameronAgent/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode("utf-8", errors="replace")

    soup = BeautifulSoup(html, "html.parser")

    old_french = _get_section_text(soup, "Old French")
    modern_english = _get_section_text(soup, "Modern English")
    interpretation = _get_section_text(soup, "Interpretation")

    if not old_french and not modern_english:
        raise RuntimeError(
            f"Could not find expected sections on page: {url}\n"
            "The page structure may have changed or the quatrain may not exist."
        )

    # Normalise the reference to uppercase canonical form (e.g. C3Q26)
    century_num = century_slug[1:]
    quatrain_num = str(int(quatrain_slug[1:]))  # drop leading zeros for display
    canonical_ref = f"C{century_num}Q{quatrain_num}"

    return QuatrainData(
        reference=canonical_ref,
        url=url,
        old_french=old_french,
        modern_english=modern_english,
        interpretation=interpretation,
    )
