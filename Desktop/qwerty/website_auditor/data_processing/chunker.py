"""
data_processing/chunker.py  —  CHUNKING
"""


def chunk_documents(documents: list[dict], chunk_size: int = 1500, overlap: int = 200) -> list[dict]:
    print(f"\n✂️  [CHUNKING] chunk_size={chunk_size} chars  |  overlap={overlap} chars")
    all_chunks = []

    for doc in documents:
        pieces = _split_text(doc["content"], chunk_size, overlap)
        for i, piece in enumerate(pieces):
            all_chunks.append({
                "chunk_id":    f"{doc['filename']}::chunk_{i}",
                "filename":    doc["filename"],
                "chunk_index": i,
                "text":        piece.strip(),
            })
        print(f"   📄 {doc['filename']}  →  {len(pieces)} chunk(s)")

    print(f"\n   📊 Total chunks created: {len(all_chunks)}")
    return all_chunks


def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        end = start + chunk_size
        if end >= len(text):
            chunks.append(text[start:])
            break
        split_at = _find_split_point(text, start, end)
        chunks.append(text[start:split_at])
        start = max(start + 1, split_at - overlap)
    return [c for c in chunks if c.strip()]


def _find_split_point(text: str, start: int, end: int) -> int:
    window = text[start:end]
    idx = window.rfind("\n\n")
    if idx > len(window) // 2:
        return start + idx + 2
    for punct in (". ", ".\n", "! ", "? "):
        idx = window.rfind(punct)
        if idx > len(window) // 2:
            return start + idx + len(punct)
    idx = window.rfind(" ")
    if idx > 0:
        return start + idx + 1
    return end