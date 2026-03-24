"""
data_processing/document_loader.py  —  INGESTION
"""

import os
import glob
import sys


def load_documents(docs_folder: str) -> list[dict]:
    txt_files = sorted(glob.glob(os.path.join(docs_folder, "*.txt")))

    if not txt_files:
        print(f"\n[ERROR] No .txt files found in '{docs_folder}'.")
        sys.exit(1)

    print(f"\n📂 [INGESTION] Loading {len(txt_files)} file(s) from '{docs_folder}' ...")

    documents = []
    total_chars = 0

    for filepath in txt_files:
        filename = os.path.basename(filepath)
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read().strip()
            if not content:
                print(f"   ⚠️  Skipped (empty): {filename}")
                continue
            documents.append({"filename": filename, "content": content})
            total_chars += len(content)
            print(f"   ✅ {filename}  ({len(content):,} chars)")
        except Exception as e:
            print(f"   ❌ Failed to read {filename}: {e}")

    if not documents:
        print("\n[ERROR] All documents failed to load.")
        sys.exit(1)

    print(f"\n   📊 {len(documents)} docs loaded — {total_chars:,} chars (~{total_chars // 4:,} tokens)")
    return documents