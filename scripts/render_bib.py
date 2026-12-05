#!/usr/bin/env python3
"""Render __Matej_Varga_bibtex_references_enriched.bib into EN and DE Hugo publications pages."""

import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIB_SRC = ROOT.parent / "__Matej_Varga_bibtex_references_enriched.bib"
BIB_STATIC = ROOT / "static" / "files" / "Matej_Varga_publications.bib"
OUT_EN = ROOT / "content" / "publications.md"
OUT_DE = ROOT / "content" / "publications.de.md"

LATEX_ACCENTS = {
    (r'\"', 'a'): 'ä', (r'\"', 'A'): 'Ä',
    (r'\"', 'o'): 'ö', (r'\"', 'O'): 'Ö',
    (r'\"', 'u'): 'ü', (r'\"', 'U'): 'Ü',
    (r'\"', 'e'): 'ë', (r'\"', 'i'): 'ï',
    (r"\'", 'a'): 'á', (r"\'", 'A'): 'Á',
    (r"\'", 'e'): 'é', (r"\'", 'E'): 'É',
    (r"\'", 'i'): 'í', (r"\'", 'I'): 'Í',
    (r"\'", 'o'): 'ó', (r"\'", 'O'): 'Ó',
    (r"\'", 'u'): 'ú', (r"\'", 'U'): 'Ú',
    (r"\'", 'c'): 'ć', (r"\'", 'C'): 'Ć',
    (r"\'", 's'): 'ś', (r"\'", 'z'): 'ź',
    (r"\'", 'n'): 'ń', (r"\'", 'y'): 'ý',
    (r"\`", 'a'): 'à', (r"\`", 'e'): 'è',
    (r"\`", 'o'): 'ò', (r"\`", 'u'): 'ù',
    (r'\^', 'a'): 'â', (r'\^', 'e'): 'ê',
    (r'\^', 'o'): 'ô', (r'\^', 'u'): 'û',
    (r'\~', 'n'): 'ñ', (r'\~', 'a'): 'ã',
    (r'\v', 'c'): 'č', (r'\v', 'C'): 'Č',
    (r'\v', 's'): 'š', (r'\v', 'S'): 'Š',
    (r'\v', 'z'): 'ž', (r'\v', 'Z'): 'Ž',
    (r'\v', 'r'): 'ř', (r'\v', 'e'): 'ě',
    (r'\v', 'n'): 'ň', (r'\v', 't'): 'ť',
    (r'\v', 'd'): 'ď',
    (r'\c', 'c'): 'ç', (r'\c', 'C'): 'Ç',
    (r'\c', 's'): 'ş',
}


def decode_latex(s: str) -> str:
    if not s:
        return ""
    # Strip embedded Springer MathJax \documentclass...\end{document} blocks
    s = re.sub(r'\\documentclass\[.*?\\end\{document\}', '', s, flags=re.S)
    s = s.replace(r'{\ss}', 'ß').replace(r'\ss', 'ß')
    s = s.replace(r'{\dj}', 'đ').replace(r'\dj', 'đ').replace(r'{\DJ}', 'Đ')
    s = s.replace(r'{\AA}', 'Å').replace(r'\AA', 'Å')
    s = s.replace(r'\H{u}', 'ű').replace(r'\H{o}', 'ő')
    s = s.replace(r'\i', 'i')

    # Handle {\'e}, {\v{s}}, {\"u}, \'e, \v{s}, etc.
    def repl_braced(m):
        cmd, ch = m.group(1), m.group(2)
        return LATEX_ACCENTS.get((cmd, ch), ch)

    s = re.sub(r'\{(\\[\'"`^~vc])\{?([A-Za-z])\}?\}', repl_braced, s)
    s = re.sub(r'(\\[\'"`^~])\{?([A-Za-z])\}?', repl_braced, s)
    s = re.sub(r'(\\v|\\c)\{([A-Za-z])\}', repl_braced, s)

    s = s.replace(r"\'", "'")
    s = s.replace(r'\&', '&').replace(r'\%', '%').replace(r'\_', '_')
    s = s.replace('--', '–')
    s = s.replace('{', '').replace('}', '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def parse_bib(text: str) -> list[dict]:
    entries = []
    i = 0
    n = len(text)
    while i < n:
        at = text.find('@', i)
        if at == -1:
            break
        m = re.match(r'@(\w+)\s*\{\s*([^,\s]+)\s*,', text[at:])
        if not m:
            i = at + 1
            continue
        entry_type = m.group(1).lower()
        key = m.group(2).strip()
        pos = at + m.end()
        depth = 1
        start_body = pos
        while pos < n and depth > 0:
            ch = text[pos]
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
            pos += 1
        body = text[start_body:pos - 1]
        i = pos

        fields = {}
        fpos = 0
        bn = len(body)
        while fpos < bn:
            fm = re.match(r'\s*([A-Za-z0-9_-]+)\s*=\s*', body[fpos:])
            if not fm:
                fpos += 1
                continue
            fname = fm.group(1).lower()
            fpos += fm.end()
            if fpos >= bn:
                break
            if body[fpos] == '{':
                fdepth = 1
                fpos += 1
                vstart = fpos
                while fpos < bn and fdepth > 0:
                    if body[fpos] == '{':
                        fdepth += 1
                    elif body[fpos] == '}':
                        fdepth -= 1
                    fpos += 1
                val = body[vstart:fpos - 1]
            elif body[fpos] == '"':
                fpos += 1
                vstart = fpos
                while fpos < bn and body[fpos] != '"':
                    if body[fpos] == '\\':
                        fpos += 2
                    else:
                        fpos += 1
                val = body[vstart:fpos]
                fpos += 1
            else:
                vstart = fpos
                while fpos < bn and body[fpos] not in ',\r\n':
                    fpos += 1
                val = body[vstart:fpos]
            fields[fname] = val.strip()
            # skip comma
            while fpos < bn and body[fpos] in ' ,\r\n\t':
                fpos += 1

        entries.append({"type": entry_type, "key": key, "fields": fields})
    return entries


def format_authors(raw: str) -> str:
    if not raw:
        return ""
    parts = [p.strip() for p in re.split(r'\s+and\s+', raw) if p.strip()]
    formatted = []
    for p in parts:
        p = decode_latex(p)
        if p.lower() == 'others':
            formatted.append('et al.')
            continue
        if ',' in p:
            last, first = [x.strip() for x in p.split(',', 1)]
            initials = ' '.join(f"{w[0]}." for w in first.replace('-', ' - ').split() if w and w != '-')
            name = f"{last}, {initials}" if initials else last
        else:
            name = p
        if 'varga' in name.lower():
            name = f"**{name}**"
        formatted.append(name)
    return ', '.join(formatted)


def format_entry(entry: dict, lang: str) -> str:
    f = entry["fields"]
    authors = format_authors(f.get("author", ""))
    year = decode_latex(f.get("year", ""))
    title = decode_latex(f.get("title", ""))
    journal = decode_latex(f.get("journal", ""))
    booktitle = decode_latex(f.get("booktitle", ""))
    institution = decode_latex(f.get("institution", "") or f.get("school", ""))
    publisher = decode_latex(f.get("publisher", ""))
    volume = decode_latex(f.get("volume", ""))
    number = decode_latex(f.get("number", ""))
    pages = decode_latex(f.get("pages", ""))
    doi = f.get("doi", "").strip()
    url = f.get("url", "").strip()
    abstract = decode_latex(f.get("abstract", ""))

    # Build citation line
    parts = []
    if authors:
        parts.append(authors)
    if year:
        parts.append(f"({year})")
    prefix = " ".join(parts)

    venue_bits = []
    if journal:
        v = f"*{journal}*"
        if volume:
            v += f", {volume}"
            if number:
                v += f"({number})"
        if pages:
            v += f", {pages}"
        venue_bits.append(v)
    elif booktitle:
        v = f"*{booktitle}*"
        if pages:
            v += f", pp. {pages}"
        venue_bits.append(v)
    elif institution:
        v = f"*{institution}*"
        if number:
            v += f" ({number})"
        if pages:
            v += f", {pages} pp."
        venue_bits.append(v)
    elif publisher:
        venue_bits.append(f"*{publisher}*")

    venue = ". ".join(venue_bits)

    link_str = ""
    if doi:
        doi_clean = re.sub(r'^https?://(dx\.)?doi\.org/', '', doi)
        link_str = f" · [DOI: {doi_clean}](https://doi.org/{doi_clean})"
    elif url:
        link_str = f" · [Link]({url})"

    line = f"{prefix}: **{title}**."
    if venue:
        line += f" {venue}."
    line += link_str

    if abstract:
        summary_label = "Zusammenfassung" if lang == "de" else "Abstract"
        safe_abs = html.escape(abstract)
        line += (
            f'\n\n   <details style="margin-top:0.35rem;margin-bottom:0.5rem;">'
            f'<summary style="cursor:pointer;font-size:0.875rem;opacity:0.8;">{summary_label}</summary>'
            f'<p style="margin-top:0.4rem;font-size:0.9rem;line-height:1.6;">{safe_abs}</p>'
            f'</details>'
        )

    return line


def build_markdown(entries: list[dict], lang: str) -> str:
    groups = [
        ("article", "Journal Articles" if lang == "en" else "Fachartikel", "journal-articles"),
        ("techreport", "Technical & Project Reports" if lang == "en" else "Technische Berichte und Projektberichte", "technical-reports"),
        ("inproceedings", "Conference Papers & Proceedings" if lang == "en" else "Konferenzbeiträge", "conference-papers"),
        (("book", "incollection"), "Books & Book Chapters" if lang == "en" else "Bücher und Buchkapitel", "books"),
        (("phdthesis", "mastersthesis"), "Theses" if lang == "en" else "Abschlussarbeiten", "theses"),
    ]

    if lang == "de":
        front = """---
translationKey: publications
title: "Publikationen"
description: "Vollständige Publikationsliste von Dr. Matej Varga: 80 Einträge aus BibTeX – Fachartikel, technische Berichte für CERN und swisstopo, Konferenzbeiträge, Bücher und Abschlussarbeiten."
date: 2026-12-04
hero: /images/site/background.jpg
menu:
  sidebar:
    name: Publikationen
    identifier: publications
---

Vollständige Publikationsliste ({total} Einträge), automatisch generiert aus der BibTeX-Bibliografie ([BibTeX-Datei herunterladen](../files/Matej_Varga_publications.bib)).
""".format(total=len(entries))
    else:
        front = """---
translationKey: publications
title: "Publications"
description: "Complete publication list of Dr. Matej Varga: 80 entries from BibTeX – peer-reviewed journal articles, CERN and swisstopo technical reports, conference papers, books and theses."
date: 2026-12-04
hero: /images/site/background.jpg
menu:
  sidebar:
    name: Publications
    identifier: publications
---

Complete publication list ({total} entries), rendered directly from the BibTeX bibliography ([Download full BibTeX file](../files/Matej_Varga_publications.bib)).
""".format(total=len(entries))

    out = [front]
    for gtype, gtitle, gid in groups:
        types = gtype if isinstance(gtype, tuple) else (gtype,)
        items = [e for e in entries if e["type"] in types]
        items.sort(key=lambda e: (-int(re.sub(r'\D', '', e["fields"].get("year", "0")) or 0), e["key"]))
        if not items:
            continue
        out.append(f"\n## {gtitle} ({len(items)}) {{#{gid}}}\n")
        for idx, item in enumerate(items, 1):
            out.append(f"{idx}. {format_entry(item, lang)}\n")

    return "\n".join(out)


def main():
    raw = BIB_SRC.read_text(encoding="utf-8")
    entries = parse_bib(raw)
    print(f"Parsed {len(entries)} BibTeX entries from {BIB_SRC.name}")

    BIB_STATIC.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BIB_SRC, BIB_STATIC)

    OUT_EN.write_text(build_markdown(entries, "en"), encoding="utf-8")
    OUT_DE.write_text(build_markdown(entries, "de"), encoding="utf-8")
    print(f"Wrote {OUT_EN} and {OUT_DE}")


if __name__ == "__main__":
    main()
