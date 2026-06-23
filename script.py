import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urlunparse
from collections import deque
import time
from urllib.robotparser import RobotFileParser
import json
import hashlib
import os
import pdfplumber
import re
from io import BytesIO

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

USER_AGENT = "NSUT-Bot/1.0"
PDF_USER_AGENT = "NSUT-Bot/1.0"

ALLOWED_DOMAIN = "nsut.ac.in"
MAX_PAGES = 2000
DELAY = 1.5  # seconds between requests
MAX_DEPTH = 6   # tune this after seeing real output


def normalize_url(base_url, link):
    absolute = urljoin(base_url, link)
    parsed = urlparse(absolute)

    netloc = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path

    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    if path == "":
        path = "/"

    clean = parsed._replace(scheme="https", netloc=netloc, path=path, fragment="", query="")
    return urlunparse(clean)


def is_in_scope(url):
    parsed = urlparse(url)
    if ALLOWED_DOMAIN not in parsed.netloc:
        return False
    if parsed.path.lower().endswith((".jpg", ".png", ".css", ".js", ".zip")):
        return False
    # FIX: this used to be startswith("/hi"), which also matched things like
    # /history or /highlights. Only exclude an actual /hi (Hindi) section.
    if parsed.path == "/hi" or parsed.path.startswith("/hi/"):
        return False
    return True


def load_robots(allowed_domain):
    rp = RobotFileParser()
    rp.set_url(f"https://{allowed_domain}/robots.txt")
    try:
        rp.read()
    except Exception as e:
        print(f"Could not read robots.txt ({e}) — proceeding without restrictions")
        rp = None
    return rp


def crawl(seed_url):
    rp = load_robots(ALLOWED_DOMAIN)

    frontier = deque([(seed_url, 0)])
    visited = set()
    queued = {seed_url}
    pdf_links = set()

    while frontier and len(visited) < MAX_PAGES:
        url, depth = frontier.popleft()
        if url in visited:
            continue

        if rp and not rp.can_fetch(USER_AGENT, url):
            print(f"Skipped (robots disallowed): {url}")
            visited.add(url)
            continue

        visited.add(url)
        print(f"Crawling (depth {depth}): {url}")

        try:
            resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=5, verify=False)
        except requests.RequestException as e:
            print(f"Failed: {url} ({e})")
            continue

        if "text/html" not in resp.headers.get("Content-Type", ""):
            continue

        # FIX: previously there was an early
        #     if depth >= MAX_DEPTH: continue
        # right here, which skipped scanning this page for links entirely —
        # including any PDF links sitting on it. That meant any PDF linked
        # from a page at exactly MAX_DEPTH was never discovered. Now we
        # always scan for links; depth only controls whether we keep
        # crawling *further* (non-PDF) pages.
        soup = BeautifulSoup(resp.text, "html.parser")
        pdf_matches = re.findall(r'https?://[^"\']+\.pdf|/[^"\']+\.pdf',resp.text, flags=re.IGNORECASE)
        for pdf in pdf_matches:
            pdf_url = normalize_url(url, pdf)

            if is_in_scope(pdf_url):
                pdf_links.add(pdf_url)

        for a_tag in soup.find_all("a", href=True):
            link = normalize_url(url, a_tag["href"])

            if ".pdf" in link.lower():
                if is_in_scope(link):
                    if link not in pdf_links:
                        print(f"  Found PDF: {link}")
                    pdf_links.add(link)
                continue

            if depth < MAX_DEPTH and is_in_scope(link) and link not in visited and link not in queued:
                queued.add(link)
                frontier.append((link, depth + 1))

        time.sleep(DELAY)

    print(f"\nCrawl finished: {len(visited)} pages visited, {len(pdf_links)} PDF links found.")
    return visited, pdf_links


def save_results(visited, pdf_links, filename="crawl_results.json"):
    data = {
        "pages": sorted(visited),
        "pdfs": sorted(pdf_links)
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(visited)} pages and {len(pdf_links)} PDFs to {filename}")


def extract_text(html_bytes):
    soup = BeautifulSoup(html_bytes, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "form", "noscript"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def fetch_and_extract(urls, limit=None):
    records = []
    seen_hashes = set()
    target = urls[:limit] if limit else urls

    for i, url in enumerate(target):
        print(f"Fetching {i+1}/{len(target)}: {url}")
        try:
            resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=5, verify=False)
        except requests.RequestException as e:
            print(f"Failed: {url} ({e})")
            continue
        if "text/html" not in resp.headers.get("Content-Type", ""):
            continue

        soup = BeautifulSoup(resp.content, "html.parser")
        title = soup.title.string.strip() if soup.title and soup.title.string else ""
        text = extract_text(resp.content)

        content_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
        if content_hash in seen_hashes:
            print(f"  Skipped (duplicate content): {url}")
            continue
        seen_hashes.add(content_hash)

        records.append({"url": url, "title": title, "text": text})
        time.sleep(DELAY)
    return records


def extract_pdf_text(pdf_bytes):
    text_parts = []
    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def fetch_and_extract_pdfs(pdf_urls, limit=None):
    records = []
    target = pdf_urls[:limit] if limit else pdf_urls

    for i, url in enumerate(target):
        print(f"Fetching PDF {i+1}/{len(target)}: {url}")
        try:
            resp = requests.get(url, headers={"User-Agent": PDF_USER_AGENT}, timeout=15, verify=False)
        except requests.RequestException as e:
            print(f"Failed: {url} ({e})")
            continue

        if resp.status_code != 200:
            print(f"  Skipped (status {resp.status_code}): {url}")
            continue

        # FIX: validate that we actually got a PDF back before handing it to
        # pdfplumber. Without this, a blocked/redirected request that returns
        # an HTML error page with status 200 fails inside the parser and gets
        # misreported as "could not parse PDF" instead of the real cause.
        content_type = resp.headers.get("Content-Type", "").lower()
        if "pdf" not in content_type and not resp.content[:4] == b"%PDF":
            print(f"  Skipped (not actually a PDF, Content-Type='{content_type}'): {url}")
            continue

        try:
            text = extract_pdf_text(resp.content)
        except Exception as e:
            print(f"  Could not parse PDF ({e}): {url}")
            continue

        if not text.strip():
            print(f"  WARNING: no extractable text (likely scanned image): {url}")

        records.append({"url": url, "text": text})
        time.sleep(DELAY)
    return records



import json
import re
import uuid

MIN_TEXT_LENGTH = 150   # 1

BOILERPLATE_PATTERNS = [                          # 2
    r"^Skip to (main )?content$",
]

def is_boilerplate_line(line):
    return any(re.match(p, line, flags=re.IGNORECASE) for p in BOILERPLATE_PATTERNS)

def clean_text(text):
    lines = text.split("\n")
    lines = [l for l in lines if not is_boilerplate_line(l.strip())]   # 3
    return "\n".join(lines).strip()

def build_knowledge_base(pages_path="extracted_pages.json", pdfs_path="extracted_pdfs.json", out_path="knowledge_base.json"):
    with open(pages_path, "r", encoding="utf-8") as f:
        pages = json.load(f)
    with open(pdfs_path, "r", encoding="utf-8") as f:
        pdfs = json.load(f)

    docs = []
    dropped = 0

    for p in pages:
        text = clean_text(p["text"])
        if len(text) < MIN_TEXT_LENGTH:           # 4
            dropped += 1
            continue
        docs.append({
            "id": str(uuid.uuid4()),                # 5
            "source_url": p["url"],
            "source_type": "html",
            "title": p.get("title", ""),
            "text": text
        })

    for pdf in pdfs:
        text = clean_text(pdf["text"])
        if len(text) < MIN_TEXT_LENGTH:
            dropped += 1
            continue
        docs.append({
            "id": str(uuid.uuid4()),
            "source_url": pdf["url"],
            "source_type": "pdf",
            "title": "",
            "text": text
        })

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(docs, f, indent=2, ensure_ascii=False)

    print(f"Kept {len(docs)} documents, dropped {dropped} (too short / empty)")

# if __name__ == "__main__":
#     build_knowledge_base()

# if __name__ == "__main__":
#     pages, pdfs = crawl("https://nsut.ac.in")
#     save_results(pages, pdfs)

#     with open("crawl_results.json", "r", encoding="utf-8") as f:
#         data = json.load(f)

#     pdf_records = fetch_and_extract_pdfs(data["pdfs"])
#     page_records = fetch_and_extract(data["pages"])
#     with open("extracted_pages.json", "w", encoding="utf-8") as f:
#         json.dump(page_records, f, indent=2, ensure_ascii=False)

#     with open("extracted_pdfs.json", "w", encoding="utf-8") as f:
#         json.dump(pdf_records, f, indent=2, ensure_ascii=False)
#     print(f"Processed {len(pdf_records)} PDFs")


import json

with open("knowledge_base.json", encoding="utf-8") as f:
    docs = json.load(f)

pdfs = [d for d in docs if d["source_type"] == "pdf"]

pdfs = sorted(pdfs, key=lambda x: len(x["text"]), reverse=True)

for pdf in pdfs[:10]:
    print("\n" + "="*80)
    print("Length:", len(pdf["text"]))
    print("URL:", pdf["source_url"])
    print(pdf["text"][:500])


