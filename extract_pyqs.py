import json
import re
from pypdf import PdfReader

PDF_PATH = r"C:\Users\91884\OneDrive\Desktop\sarthak\life\psychology\UGC NET\PAPER 2\UGC_NET_Psychology_QBOOK_2022.pdf"
OUT_PATH = r"a:\money\telegram-bot\questions.json"
LETTERS = ["A", "B", "C", "D"]
LETTER_TO_IDX = {"A": 0, "B": 1, "C": 2, "D": 3}
BAD_TERMS = (
    "match list",
    "list i",
    "list-i",
    "passage",
    "assertion",
    "choose the correct",
    "choose the most",
    "statement i",
    "statements:",
)


def parse_paper(q_pages, key_text, paper_label):
    ans_map = {}
    for m in re.finditer(r"\b(\d{1,3})\s+([ABCD1234])\b", key_text):
        v = m.group(2)
        ans_map[int(m.group(1))] = LETTER_TO_IDX[v] if v in LETTER_TO_IDX else int(v) - 1

    full = "\n".join(q_pages)
    chunks = re.split(r"\n\s*(\d{1,3})\.\s+", "\n" + full)
    items = []
    for i in range(1, len(chunks) - 1, 2):
        qnum = int(chunks[i])
        body = chunks[i + 1].strip()
        if qnum not in ans_map:
            continue
        if any(b in body.lower() for b in BAD_TERMS):
            continue
        m = re.search(
            r"^(.*?)\s*\(A\)\s*(.*?)\s*\(B\)\s*(.*?)\s*\(C\)\s*(.*?)\s*\(D\)\s*(.*?)(?:\n|$)",
            body,
            re.S,
        ) or re.search(
            r"^(.*?)\s*\(1\)\s*(.*?)\s*\(2\)\s*(.*?)\s*\(3\)\s*(.*?)\s*\(4\)\s*(.*?)(?:\n|$)",
            body,
            re.S,
        ) or re.search(
            r"^(.*?)\s*A\.\s*(.*?)\s*B\.\s*(.*?)\s*C\.\s*(.*?)\s*D\.\s*(.*?)(?:\n|$)",
            body,
            re.S,
        )
        if not m:
            continue
        q = re.sub(r"\s+", " ", m.group(1)).strip()
        opts = [re.sub(r"\s+", " ", m.group(k)).strip() for k in range(2, 6)]
        if not (20 <= len(q) <= 230):
            continue
        if any(not (1 <= len(o) <= 95) for o in opts):
            continue
        idx = ans_map[qnum]
        items.append({
            "exam": "UGC NET Psychology",
            "year": paper_label,
            "question": q,
            "options": opts,
            "correct_index": idx,
            "explanation": f"Official PYQ answer: ({LETTERS[idx]}) {opts[idx][:140]}",
        })
    return items


def main():
    reader = PdfReader(PDF_PATH)
    key_pages = []
    for idx in range(min(360, len(reader.pages))):
        t = reader.pages[idx].extract_text() or ""
        if "ANSWER KEY" in t.upper()[:150]:
            key_pages.append(idx)

    extracted = []
    prev_start = 4
    for paper_no, kp in enumerate(key_pages, 1):
        q_texts = [(reader.pages[p].extract_text() or "") for p in range(prev_start, kp)]
        k_text = (reader.pages[kp].extract_text() or "")
        if kp + 1 < len(reader.pages):
            k_text += "\n" + (reader.pages[kp + 1].extract_text() or "")
        batch = parse_paper(q_texts, k_text, f"PYQ Set {paper_no} (2012-2022)")
        print(f"Paper {paper_no} (pages {prev_start+1}-{kp}): {len(batch)} clean MCQs")
        extracted.extend(batch)
        prev_start = kp + 2
        if len(extracted) >= 180:
            break

    with open(OUT_PATH, "r", encoding="utf-8") as f:
        existing = json.load(f)

    seen = {re.sub(r"\W+", "", x["question"].lower()) for x in existing}
    added = 0
    for item in extracted:
        sig = re.sub(r"\W+", "", item["question"].lower())
        if sig in seen:
            continue
        seen.add(sig)
        existing.append(item)
        added += 1

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)

    print(f"\nDONE! Added {added} real PYQs. Total questions in bank: {len(existing)}")


if __name__ == "__main__":
    main()
