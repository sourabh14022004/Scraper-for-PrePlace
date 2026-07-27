import os
import glob
import json
import pandas as pd
from collections import defaultdict, Counter
from pipeline.normalizer import (
    normalize_company,
    normalize_topic,
    normalize_difficulty,
    normalize_round_type
)
from pipeline.deduplicator import deduplicate_questions

def run_etl_pipeline(raw_dir="data/raw", cleaned_dir="data/cleaned"):
    os.makedirs(cleaned_dir, exist_ok=True)
    print("=== Starting PlacePrep ETL Pipeline ===")
    
    raw_files = glob.glob(os.path.join(raw_dir, "*.json"))
    if not raw_files:
        print(f"[WARN] No raw JSON files found in {raw_dir}")
        return
        
    raw_records = []
    for rf in raw_files:
        try:
            with open(rf, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    raw_records.extend(data)
                elif isinstance(data, dict):
                    raw_records.append(data)
        except Exception as e:
            print(f"[ERR] Failed to load {rf}: {e}")
            
    print(f"Loaded {len(raw_records)} raw records from {len(raw_files)} files.")
    
    # Step 1: Normalization
    normalized_records = []
    for r in raw_records:
        norm_company = normalize_company(r.get("company"))
        norm_topic = normalize_topic(r.get("topic"))
        norm_diff = normalize_difficulty(r.get("difficulty"))
        norm_round = normalize_round_type(r.get("round_type"))
        
        normalized_records.append({
            "company_name": norm_company,
            "role_level": r.get("role_level", "SDE-1"),
            "round_type": norm_round,
            "topic": norm_topic,
            "question_title": r.get("question_title", "Untitled Question").strip(),
            "difficulty": norm_diff,
            "frequency_pct": r.get("frequency_pct", 50.0),
            "source_url": r.get("source_url"),
            "source_type": r.get("source_type", "Extracted Scraping Source"),
            "date_added": "2026-07-27"
        })
        
    # Step 2: Deduplication
    cleaned_questions = deduplicate_questions(normalized_records)
    
    # Step 3: Compute Company Analytics & Master Profiles
    company_stats = defaultdict(lambda: {
        "questions_count": 0,
        "topics_counter": Counter(),
        "difficulty_counter": Counter(),
        "round_types_counter": Counter()
    })
    
    for q in cleaned_questions:
        comp = q["company_name"]
        company_stats[comp]["questions_count"] += 1
        company_stats[comp]["topics_counter"][q["topic"]] += 1
        company_stats[comp]["difficulty_counter"][q["difficulty"]] += 1
        company_stats[comp]["round_types_counter"][q["round_type"]] += 1

    companies_master = []
    topic_frequencies = {}

    for comp, stats in company_stats.items():
        total_q = stats["questions_count"]
        top_topics = []
        for top, cnt in stats["topics_counter"].most_common(10):
            pct = round((cnt / total_q) * 100, 1)
            top_topics.append({"topic": top, "count": cnt, "frequency_pct": pct})
            
        diff_split = {
            "easy_pct": round((stats["difficulty_counter"]["Easy"] / total_q) * 100, 1),
            "medium_pct": round((stats["difficulty_counter"]["Medium"] / total_q) * 100, 1),
            "hard_pct": round((stats["difficulty_counter"]["Hard"] / total_q) * 100, 1),
        }

        # Company classification
        company_type = "FAANG" if comp in ["Google", "Amazon", "Microsoft", "Meta / Facebook", "Apple", "Netflix"] else (
            "Service Company" if comp in ["TCS", "Infosys", "Wipro", "Accenture", "Cognizant / CTS"] else "Indian Product / Startup"
        )

        companies_master.append({
            "company_name": comp,
            "company_type": company_type,
            "total_questions_in_db": total_q,
            "difficulty_distribution": diff_split,
            "top_topics": top_topics,
            "round_structure": [
                {"round_number": 1, "round_type": "Online Assessment (OA)", "duration_min": 90, "description": "2 Medium DSA / Aptitude Questions"},
                {"round_number": 2, "round_type": "Technical DSA Round", "duration_min": 60, "description": "Data Structures & Problem Solving"},
                {"round_number": 3, "round_type": "System Design / LLD Round", "duration_min": 45, "description": "OOP Design & Architecture"},
                {"round_number": 4, "round_type": "HR & Behavioral Round", "duration_min": 30, "description": "STAR Method & Cultural Fit"}
            ]
        })
        
        topic_frequencies[comp] = top_topics

    # Save Cleaned Output Datasets
    # 1. Questions Master (JSON & CSV)
    questions_json_path = os.path.join(cleaned_dir, "questions_master.json")
    questions_csv_path = os.path.join(cleaned_dir, "questions_master.csv")
    with open(questions_json_path, "w", encoding="utf-8") as f:
        json.dump(cleaned_questions, f, indent=2, ensure_ascii=False)
    pd.DataFrame(cleaned_questions).to_csv(questions_csv_path, index=False)
    print(f"[EXPORTED] {len(cleaned_questions)} questions -> {questions_json_path} & {questions_csv_path}")

    # 2. Companies Master (JSON & CSV)
    companies_json_path = os.path.join(cleaned_dir, "companies_master.json")
    companies_csv_path = os.path.join(cleaned_dir, "companies_master.csv")
    with open(companies_json_path, "w", encoding="utf-8") as f:
        json.dump(companies_master, f, indent=2, ensure_ascii=False)
    pd.DataFrame(companies_master).to_csv(companies_csv_path, index=False)
    print(f"[EXPORTED] {len(companies_master)} company profiles -> {companies_json_path} & {companies_csv_path}")

    # 3. Topic Frequencies (JSON)
    topic_freq_path = os.path.join(cleaned_dir, "topic_frequencies.json")
    with open(topic_freq_path, "w", encoding="utf-8") as f:
        json.dump(topic_frequencies, f, indent=2, ensure_ascii=False)
    print(f"[EXPORTED] Topic frequencies -> {topic_freq_path}")

    print("=== PlacePrep ETL Pipeline Execution Completed Successfully ===")

if __name__ == "__main__":
    run_etl_pipeline()
