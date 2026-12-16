import os
import re
from urllib.parse import urlparse

import httpx

BOARDS = ("linkedin.", "indeed.", "glassdoor.", "naukri.", "monster.", "ziprecruiter.", "simplyhired.")


def is_official(url: str, company: str) -> bool:
    host = urlparse(url).netloc.lower()
    if any(b in host for b in BOARDS):
        return False
    slug = re.sub(r"[^a-z0-9]", "", company.lower())
    return bool(slug) and slug in re.sub(r"[^a-z0-9]", "", host)


def search(company: str, role: str, n: int = 6) -> list[str]:
    r = httpx.get(
        "https://api.search.brave.com/res/v1/web/search",
        params={"q": f"{company} careers {role}", "count": n},
        headers={"X-Subscription-Token": os.environ["SEARCH_API_KEY"]},
        timeout=20,
    )
    r.raise_for_status()
    return [x["url"] for x in r.json().get("web", {}).get("results", [])]
