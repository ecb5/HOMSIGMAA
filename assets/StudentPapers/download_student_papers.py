#!/usr/bin/env python3
"""
Download every PDF linked from the HOM-SIGMAA student paper contest page.

Usage:
    python3 download_student_papers.py

The PDFs are saved in the CURRENT DIRECTORY, so run it from the folder
where you want them (for example ./assets/StudentPapers).

Needs only Python 3.7 or newer. No extra packages.
Files that already exist are skipped, so it is safe to run again.
"""

import os
import sys
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urlunsplit, quote, unquote

PAGE = "https://homsigmaa.net/hom-sigmaa-student-paper-contest/"
HEADERS = {"User-Agent": "Mozilla/5.0 (HOM-SIGMAA paper downloader)"}


class PdfLinks(HTMLParser):
    """Collects every link on the page whose address ends in .pdf."""

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        href = dict(attrs).get("href") or ""
        if urlsplit(href).path.lower().endswith(".pdf"):
            url = urljoin(PAGE, href)
            if url not in self.links:          # skip duplicates
                self.links.append(url)


def fetch(url):
    # Re-encode the path so names with apostrophes or spaces work.
    p = urlsplit(url)
    safe = urlunsplit((p.scheme, p.netloc, quote(unquote(p.path), safe="/'"), p.query, ""))
    req = urllib.request.Request(safe, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    print("Reading", PAGE)
    parser = PdfLinks()
    parser.feed(fetch(PAGE).decode("utf-8", errors="replace"))
    urls = parser.links
    print(f"Found {len(urls)} PDF links.\n")

    saved = skipped = 0
    failed = []
    for i, url in enumerate(urls, 1):
        name = unquote(os.path.basename(urlsplit(url).path))
        label = f"[{i}/{len(urls)}] {name}"
        if os.path.exists(name):
            print(label, "- already here, skipped")
            skipped += 1
            continue
        try:
            data = fetch(url)
            if not data.startswith(b"%PDF"):
                raise ValueError("not a PDF file")
            with open(name, "wb") as f:
                f.write(data)
            print(label, "- saved")
            saved += 1
        except Exception as err:
            print(label, "- FAILED:", err)
            failed.append(url)

    print(f"\nDone. Saved {saved}, skipped {skipped}, failed {len(failed)}.")
    if failed:
        print("These could not be downloaded:")
        for u in failed:
            print("  ", u)
        sys.exit(1)


if __name__ == "__main__":
    main()
