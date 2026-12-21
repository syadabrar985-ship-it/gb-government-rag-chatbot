#!/usr/bin/env python3
"""
Refresh the knowledge base for the GB Government RAG chatbot.

Scrapes the same official pages used for the original index
(https://www.gilgitbaltistan.gov.pk/), plus fresh news/jobs detail
links discovered on the listing pages, cleans the text, chunks it,
embeds with BAAI/bge-m3 (normalized, 1024-dim) and writes a FAISS
IndexFlatIP index + metadata.json in the exact schema the app's
retriever.py expects:

    {
      "created_at": ISO-8601 UTC,
      "embedding_model": "BAAI/bge-m3",
      "embedding_dimension": 1024,
      "total_vectors": N,
      "normalize_embeddings": true,
      "chunks": [
        {"chunk_id", "document_id", "chunk_index", "title", "content",
         "source_url", "document_type", "date_collected"}, ...
      ]
    }

Usage:
    python build_index.py [--out DIR] [--skip-embed]

--skip-embed writes chunks_preview.json only (scrape/clean/chunk check).
"""

from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

BASE = "https://www.gilgitbaltistan.gov.pk"
DATE_COLLECTED = "2026-12-20"
MODEL_NAME = "BAAI/bge-m3"
DIMENSION = 1024
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
REQUEST_DELAY = 1.5  # seconds between requests (polite)
MAX_DETAIL_LINKS = 15  # per listing page (news / jobs)

# Exact seed URLs from the original metadata.json source_url fields.
SEED_URLS = [
    f"{BASE}/",
    f"{BASE}/pages/contact",
    f"{BASE}/pages/about",
    f"{BASE}/pages/projects",
    f"{BASE}/pages/government",
    f"{BASE}/pages/downloads",
    f"{BASE}/pages/jobs",
    f"{BASE}/pages/news",
    f"{BASE}/pages/laws",
    f"{BASE}/pages/acts",
    f"{BASE}/pages/governance",
    f"{BASE}/pages/transparency",
    f"{BASE}/pages/citizencorner",
    f"{BASE}/pages/gallery",
    f"{BASE}/pages/downloads?page=2",
    f"{BASE}/pages/downloads?page=3",
    f"{BASE}/pages/downloads?page=4",
    f"{BASE}/pages/downloads?page=5",
]

# Lines that are pure site chrome / placeholders wherever they appear.
JUNK_PATTERNS = [
    r"^home$", r"^contact us$", r"^learn more\.?$", r"^read more\.?$",
    r"^view all$", r"^search$", r"^menu$", r"^select subject$",
    r"^copyright.*$", r"^all rights reserved.*$",
    r"^government of gilgit baltistan$",
    r"^lorem ipsum.*$", r"^\d+$", r"^[-–—|•·\s]+$",
]
JUNK_RE = [re.compile(p, re.IGNORECASE) for p in JUNK_PATTERNS]


def fetch(session: requests.Session, url: str, retries: int = 4) -> str | None:
    for attempt in range(retries):
        try:
            resp = session.get(url, timeout=40)
            if resp.status_code == 200 and resp.text:
                return resp.text
            print(f"  ! {url} -> HTTP {resp.status_code}")
        except requests.RequestException as exc:
            print(f"  ! {url} attempt {attempt + 1}: {type(exc).__name__}")
        time.sleep(2 * (attempt + 1))
    return None


def extract_lines(html: str) -> tuple[str, list[str], list[str]]:
    """Return (title, cleaned text lines, internal links)."""
    soup = BeautifulSoup(html, "html.parser")
    title = (soup.title.get_text(strip=True) if soup.title else "") or \
        "Government Of Gilgit Baltistan"

    links = []
    for a in soup.find_all("a", href=True):
        href = urljoin(BASE + "/", a["href"].strip())
        if urlparse(href).netloc.endswith("gilgitbaltistan.gov.pk"):
            links.append(href.split("#")[0])

    for tag in soup(["script", "style", "noscript", "nav", "header",
                     "footer", "aside", "form", "svg", "iframe", "button"]):
        tag.decompose()

    main = soup.find("main") or soup.body or soup
    raw_lines = [ln.strip() for ln in main.get_text("\n").splitlines()]

    lines: list[str] = []
    seen: set[str] = set()
    for ln in raw_lines:
        ln = re.sub(r"\s+", " ", ln).strip(" \t|•·-–—")
        if len(ln) < 3:
            continue
        if any(rx.match(ln) for rx in JUNK_RE):
            continue
        key = ln.lower()
        if key in seen:  # dedupe repeated blocks within the page
            continue
        seen.add(key)
        lines.append(ln)
    return title, lines, links


def discover_detail_links(listing_url: str, links: list[str],
                          known: set[str]) -> list[str]:
    """Fresh detail links from a news/jobs listing page."""
    found: list[str] = []
    for href in links:
        if href in known or href in found:
            continue
        path = urlparse(href).path.rstrip("/")
        # Detail pages sit deeper than /pages/<section>, or carry an id.
        if re.match(r"^/pages/[^/]+/.+", path) or \
                re.search(r"[?&](id|news|job)=", href):
            if not re.search(r"\.(pdf|jpg|jpeg|png|gif|zip|docx?)$",
                             path, re.IGNORECASE):
                found.append(href)
        if len(found) >= MAX_DETAIL_LINKS:
            break
    return found


def chunk_text(text: str, size: int = CHUNK_SIZE,
               overlap: int = CHUNK_OVERLAP) -> list[str]:
    if len(text) <= size:
        return [text] if text.strip() else []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            # Prefer breaking at a sentence / word boundary.
            cut = max(text.rfind(". ", start + size // 2, end),
                      text.rfind(" ", start + size // 2, end))
            if cut > start:
                end = cut + 1
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def scrape() -> list[dict]:
    session = requests.Session()
    session.headers["User-Agent"] = (
        "Mozilla/5.0 (compatible; GB-Chatbot-KB-Refresh/1.0; "
        "polite public-page crawler)")

    urls = list(SEED_URLS)
    pages: dict[str, dict] = {}
    queue = list(urls)
    discovered: list[str] = []

    while queue:
        url = queue.pop(0)
        if url in pages:
            continue
        print(f"Fetching {url}")
        html = fetch(session, url)
        time.sleep(REQUEST_DELAY)
        if html is None:
            print(f"  SKIPPED (fetch failed): {url}")
            continue
        title, lines, links = extract_lines(html)
        pages[url] = {"url": url, "title": title, "lines": lines}
        print(f"  {len(lines)} lines, {sum(len(l) for l in lines)} chars")

        if url in (f"{BASE}/pages/news", f"{BASE}/pages/jobs"):
            new = discover_detail_links(url, links, set(urls) | set(pages))
            for href in new:
                if href not in discovered:
                    discovered.append(href)
                    queue.append(href)
            print(f"  discovered {len(new)} detail links")

    # Drop boilerplate lines that appear on most pages (nav/footer residue).
    if len(pages) > 4:
        df = Counter()
        for page in pages.values():
            for ln in set(page["lines"]):
                df[ln] += 1
        threshold = max(4, int(len(pages) * 0.6))
        boiler = {ln for ln, c in df.items()
                  if c >= threshold and len(ln) < 120}
        if boiler:
            print(f"Removing {len(boiler)} boilerplate lines "
                  f"(on >= {threshold} pages)")
            for page in pages.values():
                page["lines"] = [l for l in page["lines"] if l not in boiler]

    docs = []
    for url in urls + discovered:  # stable order: seeds first
        page = pages.get(url)
        if not page:
            continue
        text = " ".join(page["lines"])
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) < 40:
            print(f"  SKIPPED (too little text): {url}")
            continue
        docs.append({"title": page["title"], "content": text,
                     "source_url": url})
    return docs


SECTION_LABELS = {
    "/": "Government of Gilgit-Baltistan — Home",
    "/pages/contact": "Contact Us — Government of Gilgit-Baltistan",
    "/pages/about": "About Gilgit-Baltistan",
    "/pages/projects": "Government Projects",
    "/pages/government": "Government of Gilgit-Baltistan",
    "/pages/downloads": "Downloads and Notifications",
    "/pages/jobs": "Latest Government Jobs in Gilgit-Baltistan",
    "/pages/news": "Latest News — Government of Gilgit-Baltistan",
    "/pages/laws": "Laws of Gilgit-Baltistan",
    "/pages/acts": "Acts of Gilgit-Baltistan",
    "/pages/governance": "Governance",
    "/pages/transparency": "Transparency",
    "/pages/citizencorner": "Citizen Corner",
    "/pages/gallery": "Gallery",
}


def build_chunks(docs: list[dict]) -> list[dict]:
    chunks = []
    n = 0
    for d_idx, doc in enumerate(docs, start=1):
        path = urlparse(doc["source_url"]).path
        label = SECTION_LABELS.get(path, doc["title"])
        # Prefix each chunk with its section label so short listing
        # pages (jobs, contact, laws) retrieve well.
        text = f"{label}: {doc['content']}"
        for c_idx, piece in enumerate(chunk_text(text)):
            n += 1
            chunks.append({
                "chunk_id": f"chunk_{n:06d}",
                "document_id": f"doc_{d_idx:05d}",
                "chunk_index": c_idx,
                "title": doc["title"],
                "content": piece,
                "source_url": doc["source_url"],
                "document_type": "webpage",
                "date_collected": DATE_COLLECTED,
            })
    return chunks


def embed_and_write(chunks: list[dict], out_dir: Path) -> None:
    import faiss
    import numpy as np
    from sentence_transformers import SentenceTransformer

    print(f"Loading {MODEL_NAME} ...")
    model = SentenceTransformer(MODEL_NAME)
    texts = [c["content"] for c in chunks]
    print(f"Embedding {len(texts)} chunks ...")
    vectors = model.encode(
        texts, batch_size=4, normalize_embeddings=True,
        convert_to_numpy=True, show_progress_bar=True,
    ).astype("float32")
    assert vectors.shape == (len(chunks), DIMENSION), vectors.shape

    index = faiss.IndexFlatIP(DIMENSION)
    index.add(vectors)
    faiss.write_index(index, str(out_dir / "index.faiss"))

    bundle = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "embedding_model": MODEL_NAME,
        "embedding_dimension": DIMENSION,
        "total_vectors": int(index.ntotal),
        "normalize_embeddings": True,
        "chunks": chunks,
    }
    with open(out_dir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, indent=2)
    print(f"Wrote {out_dir/'index.faiss'} and {out_dir/'metadata.json'} "
          f"({index.ntotal} vectors)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).parent))
    ap.add_argument("--skip-embed", action="store_true")
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    docs = scrape()
    chunks = build_chunks(docs)
    print(f"\nDocuments: {len(docs)}  Chunks: {len(chunks)}")
    for doc in docs:
        print(f"  {doc['source_url']}  ({len(doc['content'])} chars)")

    if args.skip_embed:
        with open(out_dir / "chunks_preview.json", "w",
                  encoding="utf-8") as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)
        print("Wrote chunks_preview.json (embedding skipped)")
        return
    embed_and_write(chunks, out_dir)


if __name__ == "__main__":
    main()
