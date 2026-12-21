#!/usr/bin/env python3
import csv, json, os, re, time
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT = os.path.join(ROOT, "data", "backlinks.json")
OUT = os.path.join(ROOT, "reports")
UA = "MemoireDesDeportes-BacklinkMonitor/1.0 (+https://memoiredesdeportes.fr)"

class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            self.hrefs.extend(v for k, v in attrs if k.lower() == "href" and v)

def host(value):
    try:
        return (urlparse(value if "://" in value else "https://" + value).hostname or "").lower().removeprefix("www.")
    except ValueError:
        return ""

def check(item, domain):
    source = (item.get("source_url") or "").strip()
    base = dict(id=item.get("id",""), site=item.get("site",""), source_url=source,
                target_url=item.get("target_url",""), checked_at=datetime.now(timezone.utc).isoformat())
    if not source:
        return dict(base, status="url_missing", details="Renseigner l'URL de la page référente dans data/backlinks.json.")
    error = ""
    for attempt in range(3):
        try:
            req = Request(source, headers={"User-Agent": UA, "Accept": "text/html"})
            with urlopen(req, timeout=25) as response:
                final = response.geturl()
                content_type = response.headers.get("Content-Type","").lower()
                html = response.read(3000000).decode(response.headers.get_content_charset() or "utf-8", errors="replace")
            if "html" not in content_type and not re.search(r"<a\b", html, re.I):
                return dict(base, status="not_html", final_url=final, details="Réponse non HTML.")
            parser = Anchors()
            parser.feed(html)
            target = host(domain)
            present = any((lambda h: h == target or h.endswith("." + target))(host(urljoin(final, href))) for href in parser.hrefs)
            return dict(base, status="link_present" if present else "link_not_found",
                        final_url=final, http_status=200,
                        details="Lien trouvé." if present else "Lien non détecté dans le HTML ; contrôle manuel conseillé.")
        except HTTPError as exc:
            error = "HTTP " + str(exc.code)
            if exc.code in (404, 410):
                return dict(base, status="source_unavailable", http_status=exc.code, details=error)
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            error = str(exc)[:240]
        if attempt < 2:
            time.sleep(2 * (attempt + 1))
    return dict(base, status="check_error", details=error or "Échec de vérification.")

def main():
    with open(INPUT, encoding="utf-8") as f:
        config = json.load(f)
    rows = [check(x, config.get("target_domain","memoiredesdeportes.fr")) for x in config.get("backlinks",[])]
    os.makedirs(OUT, exist_ok=True)
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"],0) + 1
    report = {"target_domain": config.get("target_domain"), "generated_at": datetime.now(timezone.utc).isoformat(),
              "total": len(rows), "counts": counts, "results": rows,
              "notice": "Vérifie uniquement les URL renseignées ; ne découvre pas tous les backlinks du Web."}
    with open(os.path.join(OUT,"latest.json"),"w",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    fields = ["site","source_url","final_url","target_url","status","http_status","checked_at","details"]
    with open(os.path.join(OUT,"latest.csv"),"w",encoding="utf-8-sig",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=fields,delimiter=";")
        writer.writeheader()
        writer.writerows({k:r.get(k,"") for k in fields} for r in rows)
    print("Contrôle terminé :", len(rows), "entrée(s)")
    for status,count in sorted(counts.items()):
        print(status + ":", count)
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary,"a",encoding="utf-8") as f:
            f.write("## Surveillance des backlinks\n\n")
            f.write("| Statut | Nombre |\n|---|---:|\n")
            for status,count in sorted(counts.items()):
                f.write("| " + status + " | " + str(count) + " |\n")

if __name__ == "__main__":
    main()
