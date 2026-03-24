"""
website_auditor.py  —  Entry Point
────────────────────────────────────
Run this file to start the auditor.

    python website_auditor.py

Docs are loaded ONCE from Korey-Lecture/ at startup.
Then audit as many URLs as you want without reloading.
"""

import os
import sys
from dotenv import load_dotenv
import anthropic

# data_processing: ingestion, chunking, retrieval
from data_processing.document_loader import load_documents
from data_processing.chunker         import chunk_documents
from data_processing.retriever       import Retriever

# src: scraper, auditor, report writer
from src.scraper       import scrape_website, format_scraped_data
from src.auditor       import analyze_with_claude
from src.report_writer import save_report

load_dotenv()   # reads ANTHROPIC_API_KEY from .env


def main():
    print("=" * 60)
    print("   WEBSITE SEO AUDITOR  —  Powered by Claude API")
    print("=" * 60)

    # ── Validate API key ──────────────────────────────────────
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("\n[ERROR] ANTHROPIC_API_KEY not found.")
        print("  Open .env and add:  ANTHROPIC_API_KEY=sk-ant-...")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    # ── STEP 1: Ingest docs from Korey-Lecture/ (once) ───────
    docs = load_documents(docs_folder="./Korey-Lecture")

    # ── STEP 2: Chunk docs (once) ─────────────────────────────
    chunks = chunk_documents(docs)

    # ── STEP 3: Build TF-IDF retrieval index (once) ──────────
    retriever = Retriever(chunks)

    print("\n✅ Ready — docs loaded, chunked, indexed.")
    print("   You can now audit multiple URLs without reloading.\n")

    # ── Audit loop ────────────────────────────────────────────
    while True:
        print("-" * 60)
        url = input("🔗 Enter website URL to audit (or 'quit' to exit): ").strip()

        if url.lower() in ("quit", "exit", "q"):
            print("\n👋 Goodbye!")
            break

        if not url:
            continue

        # Scrape the website
        scraped = scrape_website(url)
        if scraped is None:
            print("   Could not scrape that URL. Try another.\n")
            continue

        website_str = format_scraped_data(scraped)

        # Retrieve only the relevant chunks for this website
        relevant_chunks = retriever.get_relevant_chunks(website_str, top_k=20)

        # Send to Claude and get the audit report
        report = analyze_with_claude(client, relevant_chunks, website_str)

        # Print report
        print("\n" + "=" * 60)
        print(report)
        print("=" * 60)

        # Optionally save to file
        choice = input("\n💾 Save report to file? (y/n): ").strip().lower()
        if choice == "y":
            path = save_report(url, report)
            print(f"   ✅ Saved → {path}\n")


if __name__ == "__main__":
    main()