import os
import glob
import json
import re
import pandas as pd
from pathlib import Path

def parse_leetcode_csv(file_path):
    """Extracts question records from company CSV files (e.g., Amazon.csv, Google.csv)."""
    questions = []
    company_name = Path(file_path).stem.replace("_", " ").title()
    
    try:
        df = pd.read_csv(file_path)
        # Normalize column headers
        df.columns = [c.strip().lower() for c in df.columns]
        
        for idx, row in df.iterrows():
            title = row.get("title") or row.get("name") or row.get("problem") or row.get("question")
            if not title or pd.isna(title):
                continue
                
            difficulty = row.get("difficulty") or row.get("level") or "Medium"
            frequency = row.get("frequency") or row.get("frequency %") or row.get("freq") or None
            url = row.get("url") or row.get("link") or row.get("leetcode link") or None
            topic = row.get("topic") or row.get("topics") or row.get("category") or "DSA/Coding"

            questions.append({
                "company": company_name,
                "role_level": "SDE-1",
                "round_type": "Coding Round",
                "topic": str(topic) if topic and not pd.isna(topic) else "DSA/Coding",
                "question_title": str(title).strip(),
                "difficulty": str(difficulty).capitalize() if difficulty and not pd.isna(difficulty) else "Medium",
                "frequency_pct": float(str(frequency).replace("%", "").strip()) if frequency and not pd.isna(frequency) and str(frequency).replace("%", "").replace(".", "").strip().isdigit() else None,
                "source_url": str(url) if url and not pd.isna(url) else None,
                "source_type": "GitHub Repo (LeetCode Company-wise)",
                "raw_file": os.path.basename(file_path)
            })
    except Exception as e:
        pass
        
    return questions

def parse_markdown_questions(file_path, default_topic="General Technical"):
    """Extracts numbered/bulleted questions from Markdown files."""
    questions = []
    filename = os.path.basename(file_path)
    
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            
        current_section = default_topic
        
        for line in lines:
            line_str = line.strip()
            # Capture headings as topic categories
            if line_str.startswith("#"):
                current_section = re.sub(r"[#*`]", "", line_str).strip()
                continue
                
            # Capture question patterns (1. What is ..., - Explain ..., ### Q: ...)
            q_match = re.match(r"^(?:\d+[\.\)]|[\-\*]|Q\d*[:\.]?)\s+(.*?\?)", line_str, re.IGNORECASE)
            if q_match:
                q_text = q_match.group(1).strip()
                if len(q_text) > 10:
                    questions.append({
                        "company": "General Product",
                        "role_level": "SDE-1",
                        "round_type": "Technical Round",
                        "topic": current_section if current_section else default_topic,
                        "question_title": q_text,
                        "difficulty": "Medium",
                        "frequency_pct": None,
                        "source_url": None,
                        "source_type": "GitHub Repo (Markdown Collection)",
                        "raw_file": filename
                    })
    except Exception as e:
        pass
        
    return questions

def parse_all_github_repos(repos_dir="data/github_repos", output_file="data/raw/github_questions.json"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    all_questions = []
    
    print(f"=== Parsing GitHub Repositories in {repos_dir} ===")
    
    # 1. Parse CSV files
    csv_files = glob.glob(os.path.join(repos_dir, "**", "*.csv"), recursive=True)
    print(f"Found {len(csv_files)} CSV files in GitHub repositories.")
    for csv_path in csv_files:
        qs = parse_leetcode_csv(csv_path)
        all_questions.extend(qs)
        
    # 2. Parse Markdown QA files
    md_files = glob.glob(os.path.join(repos_dir, "**", "*.md"), recursive=True)
    print(f"Found {len(md_files)} Markdown files in GitHub repositories.")
    for md_path in md_files:
        topic_hint = "General Tech"
        if "react" in md_path.lower():
            topic_hint = "ReactJS / Frontend"
        elif "javascript" in md_path.lower() or "js" in md_path.lower():
            topic_hint = "JavaScript"
        elif "node" in md_path.lower() or "backend" in md_path.lower():
            topic_hint = "NodeJS / Backend"
        elif "sql" in md_path.lower() or "dbms" in md_path.lower():
            topic_hint = "SQL & Databases"
        elif "system-design" in md_path.lower() or "lld" in md_path.lower() or "hld" in md_path.lower():
            topic_hint = "System Design"
        elif "behavioral" in md_path.lower() or "hr" in md_path.lower():
            topic_hint = "HR / Behavioral"
        elif "aptitude" in md_path.lower():
            topic_hint = "Aptitude"
            
        qs = parse_markdown_questions(md_path, default_topic=topic_hint)
        all_questions.extend(qs)
        
    print(f"Total extracted records from GitHub repos: {len(all_questions)}")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_questions, f, indent=2, ensure_ascii=False)
        
    print(f"[SAVED] Raw GitHub parsed data written to {output_file}")
    return all_questions

if __name__ == "__main__":
    parse_all_github_repos()
