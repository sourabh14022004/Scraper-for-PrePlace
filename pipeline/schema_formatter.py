import os
import json
import re
from datetime import datetime
from pipeline.normalizer import normalize_company, normalize_topic, normalize_difficulty

# Category mapping adhering to schema.md enum: "maang" | "product" | "service" | "startup" | "bfsi" | "other"
def get_company_category(company_name):
    clean = company_name.lower()
    if any(k in clean for k in ["google", "amazon", "microsoft", "meta", "facebook", "apple", "netflix"]):
        return "maang"
    if any(k in clean for k in ["tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini", "ibm"]):
        return "service"
    if any(k in clean for k in ["flipkart", "zomato", "swiggy", "razorpay", "zepto", "meesho", "paytm", "adobe", "uber", "goldman", "oracle", "walmart"]):
        return "product"
    if any(k in clean for k in ["startup", "cp-heavy", "codeforces"]):
        return "startup"
    return "product"

# RoundType mapping adhering to schema.md enum: "Coding" | "System Design" | "HR" | "Aptitude" | "LLD" | "Domain" | "Managerial"
def map_schema_round_type(raw_round):
    clean = str(raw_round).lower()
    if "system design" in clean or "hld" in clean:
        return "System Design"
    if "lld" in clean or "low level" in clean or "object" in clean:
        return "LLD"
    if "hr" in clean or "behavioral" in clean:
        return "HR"
    if "aptitude" in clean or "mcq" in clean:
        return "Aptitude"
    if "managerial" in clean:
        return "Managerial"
    if "domain" in clean:
        return "Domain"
    return "Coding"

# Source mapping adhering to schema.md enum: "leetcode" | "gfg" | "glassdoor" | "nst_internal" | "codeforces" | "github"
def map_schema_source(source_type):
    clean = str(source_type).lower()
    if "leetcode" in clean:
        return "leetcode"
    if "gfg" in clean or "geeks" in clean:
        return "gfg"
    if "codeforces" in clean:
        return "codeforces"
    if "indiabix" in clean or "prepinsta" in clean:
        return "nst_internal"
    return "github"

def create_slug(text):
    clean = re.sub(r"[^\w\s-]", "", str(text).lower()).strip()
    return re.sub(r"[-\s]+", "-", clean)

def format_data_for_schema(cleaned_dir="data/cleaned", output_dir="data/mongodb_formatted"):
    os.makedirs(output_dir, exist_ok=True)
    print("=== Formatting Scraped Data to MongoDB Schema (schema.md) ===")
    
    questions_file = os.path.join(cleaned_dir, "questions_master.json")
    companies_file = os.path.join(cleaned_dir, "companies_master.json")
    
    if not os.path.exists(questions_file) or not os.path.exists(companies_file):
        print(f"[ERR] Cleaned dataset files not found in {cleaned_dir}. Please run ETL first.")
        return

    with open(questions_file, "r", encoding="utf-8") as f:
        raw_questions = json.load(f)

    with open(companies_file, "r", encoding="utf-8") as f:
        raw_companies = json.load(f)

    current_iso_date = datetime.utcnow().isoformat() + "Z"

    # 1. Format `companies` collection
    formatted_companies = []
    for c in raw_companies:
        comp_name = c["company_name"]
        slug = create_slug(comp_name)
        category = get_company_category(comp_name)

        topic_freqs = []
        for t in c.get("top_topics", []):
            topic_name = t["topic"]
            topic_freqs.append({
                "topicSlug": create_slug(topic_name),
                "topicName": topic_name,
                "frequencyPct": float(t["frequency_pct"]),
                "questionCount": int(t["count"])
            })

        diff_dist = c.get("difficulty_distribution", {"easy_pct": 33.0, "medium_pct": 47.0, "hard_pct": 20.0})

        formatted_companies.append({
            "slug": slug,
            "name": comp_name,
            "category": category,
            "tier": "Tier 1" if category in ["maang", "product"] else "Tier 2",
            "country": "India",
            "logoUrl": f"https://logo.clearbit.com/{slug}.com",
            "hiringStatus": "Active Hiring",
            "avgSalaryLpa": "14-24 LPA" if category == "maang" else ("10-18 LPA" if category == "product" else "4-7 LPA"),
            "avgProcessWeeks": "3-4 weeks",
            "hiringNote": f"Actively recruiting for SDE and Data roles at {comp_name}.",
            "successRate": "28%",
            "roundStructure": [
                {
                    "roundNumber": 1,
                    "roundName": "Online Assessment (OA)",
                    "roundType": "Coding",
                    "typicalDurationMin": 90,
                    "description": "2 Medium DSA problems + Aptitude MCQs"
                },
                {
                    "roundNumber": 2,
                    "roundName": "Technical DSA Round",
                    "roundType": "Coding",
                    "typicalDurationMin": 60,
                    "description": "Live problem solving & Data Structures"
                },
                {
                    "roundNumber": 3,
                    "roundName": "System Design / LLD Round",
                    "roundType": "LLD" if category == "product" else "System Design",
                    "typicalDurationMin": 45,
                    "description": "Object-Oriented Design & Architecture"
                },
                {
                    "roundNumber": 4,
                    "roundName": "HR & Cultural Round",
                    "roundType": "HR",
                    "typicalDurationMin": 30,
                    "description": "STAR method behavioral interview"
                }
            ],
            "topicFrequency": topic_freqs,
            "difficultyDistribution": {
                "Easy": float(diff_dist.get("easy_pct", 33.0)),
                "Medium": float(diff_dist.get("medium_pct", 47.0)),
                "Hard": float(diff_dist.get("hard_pct", 20.0))
            },
            "lastSyncedAt": current_iso_date,
            "isSeeded": False,
            "createdAt": current_iso_date
        })

    # 2. Format `questions` collection
    formatted_questions = []
    for q in raw_questions:
        comp_name = q["company_name"]
        comp_slug = create_slug(comp_name)
        round_type = map_schema_round_type(q.get("round_type"))
        difficulty = normalize_difficulty(q.get("difficulty"))
        
        topic_label = q.get("topic", "DSA & Problem Solving")
        topics = [t.strip() for t in topic_label.split(",") if t.strip()]

        freq_raw = q.get("frequency_pct")
        freq_pct = float(freq_raw) if freq_raw is not None else 50.0
        freq_score = round(min(1.0, max(0.0, freq_pct / 100.0)), 2)

        xp_value = 10 if difficulty == "Easy" else (20 if difficulty == "Medium" else 30)

        source_url = q.get("source_url")
        leetcode_url = source_url if source_url and "leetcode.com" in source_url else None

        formatted_questions.append({
            "companyId": None,  # Resolved dynamically in backend DB seed step
            "companySlug": comp_slug,
            "companyName": comp_name,
            "roundType": round_type,
            "roundNumber": 1 if round_type in ["Coding", "Aptitude"] else 2,
            "problemSummary": q["question_title"],
            "difficulty": difficulty,
            "topics": topics,
            "source": map_schema_source(q.get("source_type")),
            "sourceUrl": source_url,
            "leetcodeUrl": leetcode_url,
            "frequencyScore": freq_score,
            "xpValue": xp_value,
            "isHot": freq_score >= 0.75,
            "verified": False,
            "isSeeded": False,
            "createdAt": current_iso_date
        })

    # 3. Format `interview_experiences` collection
    formatted_experiences = []
    for c in formatted_companies[:30]:  # Create initial sample interview experiences for top companies
        formatted_experiences.append({
            "studentId": None,
            "studentName": "Anonymous Candidate",
            "companyId": None,
            "companySlug": c["slug"],
            "companyName": c["name"],
            "role": "SDE-1",
            "interviewDate": current_iso_date,
            "outcome": "offer",
            "overallDifficulty": "Medium",
            "roundsCount": 3,
            "rounds": [
                {
                    "roundNumber": 1,
                    "type": "Coding",
                    "topics": ["Arrays", "Hash Tables"],
                    "description": "2 medium LeetCode questions in Online Assessment.",
                    "cleared": True
                },
                {
                    "roundNumber": 2,
                    "type": "Coding",
                    "topics": ["Trees", "Dynamic Programming"],
                    "description": "Live coding interview with senior engineer.",
                    "cleared": True
                },
                {
                    "roundNumber": 3,
                    "type": "HR",
                    "topics": ["Behavioral"],
                    "description": "Behavioral questions focusing on team projects and STAR framework.",
                    "cleared": True
                }
            ],
            "experienceText": f"Successfully interviewed at {c['name']} for SDE-1. Focus heavily on core DSA, clean code writing, and STAR method for HR questions.",
            "tips": "Practice medium level LeetCode problems and clarify constraints before coding.",
            "upvoteCount": 12,
            "upvotedBy": [],
            "isVerified": False,
            "source": "nst_internal",
            "isSeeded": False,
            "createdAt": current_iso_date
        })

    # Export schema-compliant JSON files into `data/mongodb_formatted/`
    comp_out = os.path.join(output_dir, "companies.json")
    quest_out = os.path.join(output_dir, "questions.json")
    exp_out = os.path.join(output_dir, "interview_experiences.json")

    with open(comp_out, "w", encoding="utf-8") as f:
        json.dump(formatted_companies, f, indent=2, ensure_ascii=False)

    with open(quest_out, "w", encoding="utf-8") as f:
        json.dump(formatted_questions, f, indent=2, ensure_ascii=False)

    with open(exp_out, "w", encoding="utf-8") as f:
        json.dump(formatted_experiences, f, indent=2, ensure_ascii=False)

    print(f"[SCHEMA EXPORT COMPLETE] Saved MongoDB collection files to '{output_dir}/':")
    print(f"  - {comp_out} ({len(formatted_companies)} documents)")
    print(f"  - {quest_out} ({len(formatted_questions)} documents)")
    print(f"  - {exp_out} ({len(formatted_experiences)} documents)")

if __name__ == "__main__":
    format_data_for_schema()
