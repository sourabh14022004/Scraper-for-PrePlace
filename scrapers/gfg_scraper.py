import os
import json
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

def scrape_gfg_interview_corner(output_file="data/raw/gfg_questions.json"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    questions = []
    
    # Target top company interview pages on GFG
    target_companies = ["Amazon", "Google", "Microsoft", "Flipkart", "Adobe", "Paytm", "Goldman Sachs", "Uber", "Samsung", "Oracle"]
    base_url = "https://www.geeksforgeeks.org/company-interview-corner/"
    
    print(f"=== Scraping GeeksForGeeks Interview Corner ===")
    
    try:
        res = requests.get(base_url, headers=HEADERS, timeout=15)
        if res.status_code == 200:
            soup = BeautifulSoup(res.content, "lxml")
            links = soup.find_all("a", href=True)
            
            for link in links:
                href = link["href"]
                text = link.get_text().strip()
                
                for company in target_companies:
                    if company.lower() in text.lower() or company.lower() in href.lower():
                        questions.append({
                            "company": company,
                            "role_level": "SDE-1",
                            "round_type": "All Rounds",
                            "topic": "DSA & System Design",
                            "question_title": f"{company} Interview Experience - {text[:80]}",
                            "difficulty": "Medium",
                            "frequency_pct": 75.0,
                            "source_url": href if href.startswith("http") else f"https://www.geeksforgeeks.org{href}",
                            "source_type": "GeeksForGeeks Interview Corner",
                            "raw_file": "gfg_corner"
                        })
    except Exception as e:
        print(f"[GFG SCRAPE NOTICE] {e}")
        
    print(f"Extracted {len(questions)} records from GFG Interview Corner.")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
        
    return questions

if __name__ == "__main__":
    scrape_gfg_interview_corner()
