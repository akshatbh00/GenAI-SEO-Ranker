"""
src/auditor.py  —  CLAUDE AUDITOR
"""

import anthropic


def _build_doc_context(chunks: list[dict]) -> str:
    grouped: dict[str, list[str]] = {}
    for chunk in chunks:
        grouped.setdefault(chunk["filename"], []).append(chunk["text"])
    parts = []
    for filename, texts in grouped.items():
        body = "\n\n".join(texts)
        parts.append(f"=== FROM: {filename} ===\n{body}")
    return "\n\n".join(parts)


def analyze_with_claude(
    client: anthropic.Anthropic,
    relevant_chunks: list[dict],
    website_data_str: str,
) -> str:
    doc_context = _build_doc_context(relevant_chunks)

    system_prompt = f"""You are a strict website SEO and ranking auditor.

You have been given excerpts from internal guideline documents that define exactly how a website must be structured and optimised to rank on search engines.

YOUR STRICT RULES:
1. Base EVERY finding ONLY on the guideline documents provided below.
2. Do NOT use general SEO knowledge, personal expertise, or any outside information.
3. If something is not mentioned in the documents, do not flag it.
4. For every issue you find, cite the exact document filename it comes from.
5. Be exhaustive — check every data point in the website data against the guidelines.
6. If the website meets a guideline correctly, list it under PASSED.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GUIDELINE DOCUMENT EXCERPTS (your only source):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{doc_context}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Always respond using EXACTLY this structure:

════════════════════════════════════════════
WEBSITE AUDIT REPORT
════════════════════════════════════════════

🔴 CRITICAL ISSUES  (key ranking guidelines violated — fix immediately)
────────────────────────────────────────────
1. [Issue Title]
   • Problem:   [what is wrong on the website]
   • Guideline: [filename — what it requires]
   • Fix:       [exactly what to change]

🟡 MODERATE ISSUES  (hurts ranking but not catastrophic)
────────────────────────────────────────────
[same format]

🟢 MINOR ISSUES  (small improvements recommended)
────────────────────────────────────────────
[same format]

✅ PASSED  (guidelines the website already meets)
────────────────────────────────────────────
- [item]: [brief note]

📋 SUMMARY
────────────────────────────────────────────
[2–3 sentences. Overall ranking health based strictly on the documents.]
"""

    user_message = (
        "Please audit the website below and identify ALL ranking issues, "
        "referencing only the guideline documents.\n\n"
        f"WEBSITE DATA:\n{website_data_str}\n\n"
        "Be thorough. Flag every violation. Only use the documents as your source."
    )

    print("\n🤖 [AUDITOR] Sending to Claude API ...")

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )

    return response.content[0].text