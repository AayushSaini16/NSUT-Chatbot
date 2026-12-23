"""Optional fresh build. Existing indexes are never overwritten."""

import argparse
import hashlib
import json
import re
import time
import unicodedata
from collections import deque
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from urllib.robotparser import RobotFileParser
from retriever import EMBEDDER

SITE = "https://nsut.ac.in"
AGENT = "NSUT-Bot/1.0"
IGNORE = {
    "click here",
    "know more",
    "know more...",
    "read more",
    "read more...",
    "view more",
    "view all",
    "back to top",
    "skip to main content",
    "for more rankings",
}


def crawl(limit):
    import requests
    import pdfplumber
    from bs4 import BeautifulSoup

    robots = RobotFileParser(SITE + "/robots.txt")
    robots.read()
    queue = deque([(SITE + "/", 0)])
    seen = set()
    while queue and len(seen) < limit:
        url, depth = queue.popleft()
        if url in seen or not robots.can_fetch(AGENT, url):
            continue
        seen.add(url)
        time.sleep(1.5)
        try:
            res = requests.get(
                url, headers={"User-Agent": AGENT}, timeout=20, allow_redirects=False
            )
            if res.status_code != 200:
                continue
            mime = res.headers.get("content-type", "").lower()
            if "application/pdf" in mime:
                with pdfplumber.open(BytesIO(res.content)) as pdf:
                    text = "\n".join(p.extract_text() or "" for p in pdf.pages)
                title = ""
                kind = "pdf"
            elif "text/html" in mime:
                soup = BeautifulSoup(res.content, "html.parser")
                if depth < 6:
                    for a in soup.select("a[href]"):
                        link = urlsplit(urljoin(url, a["href"]))
                        if (
                            link.scheme == "https"
                            and link.netloc == "nsut.ac.in"
                            and not re.search(
                                r"\.(jpg|png|css|js|zip|svg)$", link.path, re.I
                            )
                        ):
                            queue.append(
                                (
                                    link._replace(fragment="", query="").geturl(),
                                    depth + 1,
                                )
                            )
                title = soup.title.get_text(strip=True) if soup.title else ""
                for tag in soup.select("script,style,nav,header,footer,form,noscript"):
                    tag.decompose()
                text = soup.get_text("\n", strip=True)
                kind = "html"
            else:
                continue
        except Exception as error:
            print("Skipped", url, error)
            continue
        if len(text) >= 150:
            yield dict(source_url=url, source_type=kind, title=title, text=text)


def digest(text):
    return hashlib.sha256(" ".join(text.casefold().split()).encode()).hexdigest()


def clean(docs):
    unique = {}
    for doc in docs:
        text = (
            unicodedata.normalize("NFC", doc["text"])
            .replace("\u200b", "")
            .replace("\ufeff", "")
        )
        lines = [" ".join(line.split()) for line in text.splitlines()]
        text = "\n".join(
            x
            for x in lines
            if x and (doc["source_type"] != "html" or x.casefold() not in IGNORE)
        )
        if not text:
            continue
        key = digest(text)
        url = doc["source_url"]
        if key in unique:
            unique[key]["alternative_urls"].append(url)
            continue
        title = (doc.get("title") or "").strip()
        fallback = unquote(Path(urlsplit(url).path).stem).replace("_", " ").strip()
        unique[key] = dict(
            doc,
            id=key,
            text=text,
            title=title or fallback or "NSUT",
            alternative_urls=[],
        )
    return list(unique.values())


def split(text):
    start = 0
    while start < len(text):
        window = text[start : start + 1000]
        end = start + len(window)
        if end < len(text):
            for pattern in [r"\n\n", r"\n", r"[.!?]\s", r"\s"]:
                positions = [
                    m.end() for m in re.finditer(pattern, window) if m.end() >= 600
                ]
                if positions:
                    end = start + positions[-1]
                    break
        block = text[start:end].strip()
        if block:
            yield block
        if end == len(text):
            break
        start = end - 200
        if not text[start - 1].isspace():
            gap = re.search(r"\s", text[start:end])
            if gap:
                start += gap.end()


def chunks(docs):
    for doc in docs:
        seen = set()
        for block in split(doc["text"]):
            fingerprint = digest(block)
            if fingerprint in seen:
                continue
            title = doc["title"]
            embed = (
                block
                if block.splitlines()[0].casefold() == title.casefold()
                else f"Title: {title}\n\n{block}"
            )
            yield dict(
                document_id=doc["id"],
                chunk_number=len(seen),
                source_url=doc["source_url"],
                source_type=doc["source_type"],
                title=title,
                text=block,
                embedding_text=embed,
                alternative_urls=doc["alternative_urls"],
            )
            seen.add(fingerprint)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", type=Path, help="Existing knowledge_base.json")
    group.add_argument("--crawl", type=int, help="Maximum URLs to fetch")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    docs = (
        list(crawl(args.crawl))
        if args.crawl is not None
        else json.loads(args.input.read_text(encoding="utf-8-sig"))
    )
    rows = list(chunks(clean(docs)))
    if not rows:
        parser.error("No usable documents. Check input or site access.")
    from sentence_transformers import SentenceTransformer
    import faiss
    import numpy as np

    matrix = SentenceTransformer(EMBEDDER).encode(
        [r["embedding_text"] for r in rows],
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    index = faiss.IndexFlatIP(matrix.shape[1])
    index.add(np.ascontiguousarray(matrix, dtype=np.float32))
    args.output.mkdir(parents=True)
    faiss.write_index(index, str(args.output / "faiss_index_v2.bin"))
    (args.output / "metadata_v2.json").write_text(
        json.dumps(rows, ensure_ascii=False), encoding="utf-8"
    )
    print(len(docs), "input documents,", len(rows), "chunks")


if __name__ == "__main__":
    main()
