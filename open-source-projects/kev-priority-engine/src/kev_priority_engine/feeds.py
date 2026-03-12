from __future__ import annotations

import json
import urllib.parse
import urllib.request
from collections.abc import Iterable

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
EPSS_URL = "https://api.first.org/data/v1/epss"


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as file_obj:
        return json.load(file_obj)


def fetch_json(url: str, timeout: int = 30) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "kev-priority-engine/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def load_kev_cves_from_file(path: str) -> set[str]:
    payload = load_json(path)
    vulns = payload.get("vulnerabilities", [])
    return {item.get("cveID", "").strip().upper() for item in vulns if item.get("cveID")}


def fetch_kev_cves(url: str = KEV_URL) -> set[str]:
    payload = fetch_json(url)
    vulns = payload.get("vulnerabilities", [])
    return {item.get("cveID", "").strip().upper() for item in vulns if item.get("cveID")}


def _chunks(items: list[str], size: int) -> Iterable[list[str]]:
    for index in range(0, len(items), size):
        yield items[index : index + size]


def fetch_epss_scores(cves: Iterable[str], url: str = EPSS_URL) -> dict[str, float]:
    normalized = sorted({cve.strip().upper() for cve in cves if cve.strip()})
    if not normalized:
        return {}

    result: dict[str, float] = {}
    for batch in _chunks(normalized, 100):
        params = urllib.parse.urlencode({"cve": ",".join(batch)})
        payload = fetch_json(f"{url}?{params}")
        for entry in payload.get("data", []):
            cve = entry.get("cve", "").strip().upper()
            epss_value = entry.get("epss", 0)
            try:
                result[cve] = float(epss_value)
            except (TypeError, ValueError):
                result[cve] = 0.0

    return result


def deterministic_epss_fallback(cve: str) -> float:
    """Provide a stable fallback score when external EPSS feed is unavailable."""
    normalized = cve.strip().upper()
    if not normalized:
        return 0.0
    checksum = sum(ord(ch) for ch in normalized)
    return round((checksum % 100) / 100.0, 4)
