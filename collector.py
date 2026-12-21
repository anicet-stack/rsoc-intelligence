import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SOURCES = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))["sources"]
OUT = ROOT / "data" / "incidents.json"

def clean(tag):
    return tag.split("}", 1)[-1].lower()

def child_text(node, names):
    for el in node.iter():
        if clean(el.tag) in names and el.text and el.text.strip():
            return " ".join(el.text.split())
    return ""

def parse_feed(source):
    req = urllib.request.Request(source["url"], headers={"User-Agent": "RSOC-Intelligence-Pilot/0.2"})
    with urllib.request.urlopen(req, timeout=25) as response:
        raw = response.read()
    root = ET.fromstring(raw)
    items = [e for e in root.iter() if clean(e.tag) in ("item", "entry")]
    records = []
    for item in items[:35]:
        title = child_text(item, {"title"})
        link = child_text(item, {"link"})
        if not link:
            for el in item.iter():
                if clean(el.tag) == "link":
                    link = el.attrib.get("href", "")
                    if link: break
        published = child_text(item, {"pubdate", "published", "updated", "date"})
        summary = child_text(item, {"description", "summary", "content"})
        if not title or not link:
            continue
        key = hashlib.sha256((source["name"] + "|" + link).encode()).hexdigest()[:20]
        records.append({
            "id": key,
            "title": title[:350],
            "summary": summary[:900],
            "url": link,
            "published": published,
            "source": source["name"],
            "language": source["language"],
            "status": "À QUALIFIER",
            "level": "À ÉVALUER",
            "country": "",
            "city": "",
            "rdg": "",
            "category": "Non classé",
            "collected_at": datetime.now(timezone.utc).isoformat()
        })
    return records

def main():
    existing = {}
    if OUT.exists():
        try:
            for item in json.loads(OUT.read_text(encoding="utf-8")).get("items", []):
                existing[item["id"]] = item
        except Exception:
            pass

    source_status = []
    for source in SOURCES:
        if not source.get("enabled"):
            continue
        try:
            entries = parse_feed(source)
            for entry in entries:
                existing[entry["id"]] = entry
            source_status.append({"source": source["name"], "status": "OK", "items": len(entries)})
        except Exception as exc:
            source_status.append({"source": source["name"], "status": "ERREUR", "detail": str(exc)[:220]})

    items = sorted(existing.values(), key=lambda x: x.get("published", ""), reverse=True)[:250]
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "notice": "Collecte automatique de titres publics. Les niveaux, lieux et impacts ne sont pas encore évalués par l'IA ni validés par un analyste.",
        "source_status": source_status,
        "items": items
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(items)} publications conservées")

if __name__ == "__main__":
    main()
