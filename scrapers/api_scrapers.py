import os
import json
import requests

def scrape_codeforces_api(output_file="data/raw/codeforces_questions.json"):
    """Fetches competitive programming problem set from official Codeforces API."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    questions = []
    
    url = "https://codeforces.com/api/problemset.problems"
    print("=== Fetching Codeforces Problemset via Official API ===")
    
    try:
        res = requests.get(url, timeout=15)
        if res.status_code == 200:
            data = res.json()
            if data.get("status") == "OK":
                problems = data["result"].get("problems", [])[:500]  # Top 500 CP problems
                stats = data["result"].get("problemStatistics", [])
                
                stat_map = {f"{s.get('contestId')}_{s.get('index')}": s.get("solvedCount", 0) for s in stats}
                
                for p in problems:
                    contest_id = p.get("contestId")
                    idx = p.get("index")
                    name = p.get("name")
                    tags = p.get("tags", [])
                    rating = p.get("rating", 1200)
                    
                    if not name:
                        continue
                        
                    key = f"{contest_id}_{idx}"
                    solved_count = stat_map.get(key, 0)
                    
                    difficulty = "Easy" if rating < 1200 else ("Medium" if rating < 1800 else "Hard")
                    
                    questions.append({
                        "company": "FAANG & CP-Heavy Startups",
                        "role_level": "SDE-1 / SDE-2",
                        "round_type": "Coding / CP Round",
                        "topic": ", ".join(tags) if tags else "Competitive Programming",
                        "question_title": f"Codeforces {contest_id}{idx}: {name}",
                        "difficulty": difficulty,
                        "frequency_pct": min(95.0, max(20.0, float(solved_count) / 500.0)),
                        "source_url": f"https://codeforces.com/problemset/problem/{contest_id}/{idx}",
                        "source_type": "Codeforces Official API",
                        "raw_file": "codeforces_api"
                    })
    except Exception as e:
        print(f"[CODEFORCES API NOTICE] {e}")
        
    print(f"Extracted {len(questions)} records from Codeforces API.")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
        
    return questions

def scrape_reddit_json(output_file="data/raw/reddit_experiences.json"):
    """Fetches candidate interview experiences from Reddit JSON endpoints."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    questions = []
    
    subreddits = ["cscareerquestions", "developersIndia"]
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) PlacePrepBot/1.0"}
    
    print("=== Fetching Reddit Interview Experiences via Public API ===")
    
    for sub in subreddits:
        url = f"https://www.reddit.com/r/{sub}/search.json?q=interview+experience&restrict_sr=1&limit=25"
        try:
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code == 200:
                data = res.json()
                posts = data.get("data", {}).get("children", [])
                
                for p in posts:
                    pdata = p.get("data", {})
                    title = pdata.get("title", "")
                    permalink = pdata.get("permalink", "")
                    selftext = pdata.get("selftext", "")
                    
                    if "interview" in title.lower() or "offer" in title.lower():
                        # Extract company name from title if present
                        comp = "Indian Tech Company" if sub == "developersIndia" else "Global Tech Company"
                        for candidate in ["Flipkart", "Amazon", "Google", "Microsoft", "Zomato", "Swiggy", "Razorpay", "Zepto", "Meesho", "TCS", "Infosys", "Wipro", "Atlassian"]:
                            if candidate.lower() in title.lower():
                                comp = candidate
                                break
                                
                        questions.append({
                            "company": comp,
                            "role_level": "SDE-1",
                            "round_type": "All Rounds",
                            "topic": "Interview Experience & Story",
                            "question_title": title,
                            "difficulty": "Medium",
                            "frequency_pct": 70.0,
                            "source_url": f"https://www.reddit.com{permalink}",
                            "source_type": f"Reddit r/{sub}",
                            "raw_file": f"reddit_{sub}"
                        })
        except Exception as e:
            print(f"[REDDIT API NOTICE] r/{sub}: {e}")
            
    print(f"Extracted {len(questions)} records from Reddit.")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
        
    return questions

if __name__ == "__main__":
    scrape_codeforces_api()
    scrape_reddit_json()
