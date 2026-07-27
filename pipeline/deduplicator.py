import hashlib
import re

def compute_question_hash(question_record):
    """Computes a unique hash key based on company name and normalized question title."""
    company = str(question_record.get("company", "")).strip().lower()
    title = str(question_record.get("question_title", "")).strip().lower()
    clean_title = re.sub(r"[^\w\s]", "", title)
    
    key = f"{company}::{clean_title}"
    return hashlib.md5(key.encode("utf-8")).hexdigest()

def deduplicate_questions(records):
    """Removes duplicate question records based on company + title hash."""
    seen_hashes = set()
    deduped = []
    
    for r in records:
        h = compute_question_hash(r)
        if h not in seen_hashes:
            seen_hashes.add(h)
            r["question_id"] = h[:12]  # Short 12-char unique ID
            deduped.append(r)
            
    print(f"[DEDUPLICATION] Input records: {len(records)} -> Deduplicated records: {len(deduped)} (Removed {len(records) - len(deduped)} duplicates)")
    return deduped
