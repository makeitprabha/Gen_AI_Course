import json
import re
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

URL = "https://agritech.tnau.ac.in/agricultural_engineering/agriengg_govt_schemes.html"

TOPIC_KEYWORDS = {
    "soil_water": ["soil", "water", "conservation", "catchment", "river valley", "irrigation", "drip", "sprinkler"],
    "mechanisation": ["mechanisation", "mechanization", "tractor", "machinery", "equipment", "harvester", "implements", "drone"],
    "subsidy": ["subsidy", "assistance", "grant", "financial", "credit", "pattern of assistance"],
    "post_harvest": ["storage", "processing", "drying", "value addition", "cold"],
    "energy": ["solar", "bio-energy", "biogas", "renewable"],
}


def _detect_topics(text: str) -> list[str]:
    lower = text.lower()
    topics = [t for t, kws in TOPIC_KEYWORDS.items() if any(k in lower for k in kws)]
    return topics or ["general"]


def scrape_schemes(url: str = URL, out_path: str = "schemes.json") -> list[dict]:
    resp = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    container = soup.find(["main", "article"]) or soup.body or soup
    records: list[dict] = []

    # 1. Extract table rows if present (common on TNAU scheme pages)
    for row_idx, tr in enumerate(container.find_all("tr"), start=1):
        cells = [" ".join(td.get_text(" ", strip=True).split()) for td in tr.find_all(["td", "th"])]
        cells = [c for c in cells if c]
        if len(cells) < 2:
            continue
        joined = " | ".join(cells)
        if joined.lower().startswith(("no.", "s.no", "sl.no", "name of scheme")):
            continue
        title = cells[1] if len(cells) > 1 and len(cells[0]) <= 6 else cells[0]
        anchor = tr.find("a", attrs={"name": True}) or tr.find("a", id=True)
        anchor_id = (anchor.get("name") or anchor.get("id")) if anchor else f"scheme_{row_idx}"
        links = [urljoin(url, a["href"]) for a in tr.find_all("a", href=True)]
        records.append(
            {
                "id": str(anchor_id),
                "title": title[:200],
                "description": joined[:2500],
                "url": f"{url}#{anchor_id}" if anchor else url,
                "topics": _detect_topics(joined),
                "links": list(dict.fromkeys(links))[:10],
            }
        )

    # 2. Extract named scheme anchors if no table rows were captured
    if not records:
        anchors = container.find_all("a", attrs={"name": re.compile(r"^scheme", re.I)}) or container.find_all(
            "a", id=re.compile(r"^scheme", re.I)
        )
        for idx, anchor in enumerate(anchors, start=1):
            anchor_id = anchor.get("name") or anchor.get("id") or f"scheme{idx}"
            parts: list[str] = []
            node = anchor.find_next_sibling()
            while node and node.name != "hr":
                if node.find("a", attrs={"name": re.compile(r"^scheme", re.I)}):
                    break
                text = " ".join(node.get_text(" ", strip=True).split())
                if text:
                    parts.append(text)
                node = node.find_next_sibling()

            body = " ".join(parts).strip()
            if not body and anchor.parent:
                body = " ".join(anchor.parent.get_text(" ", strip=True).split())
            title = body[:140].split(".")[0].strip() or f"Scheme {idx}"
            links = [urljoin(url, a["href"]) for a in (anchor.parent or soup).find_all("a", href=True)]
            records.append(
                {
                    "id": str(anchor_id),
                    "title": title,
                    "description": body[:2500],
                    "url": f"{url}#{anchor_id}",
                    "topics": _detect_topics(f"{title} {body}"),
                    "links": list(dict.fromkeys(links))[:10],
                }
            )

    # 3. Fallback paragraph chunks
    if not records:
        paragraphs = [
            " ".join(p.get_text(" ", strip=True).split())
            for p in container.find_all(["p", "li"])
            if len(p.get_text(strip=True)) > 40
        ]
        for i, text in enumerate(paragraphs[:40], start=1):
            records.append(
                {
                    "id": f"scheme_{i}",
                    "title": text[:120],
                    "description": text[:2500],
                    "url": url,
                    "topics": _detect_topics(text),
                    "links": [],
                }
            )

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    return records


if __name__ == "__main__":
    data = scrape_schemes()
    print(f"Scraped {len(data)} entries.")