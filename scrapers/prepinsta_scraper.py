import os
import json
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def scrape_prepinsta(output_file="data/raw/prepinsta_questions.json"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    questions = []
    
    companies = [
        {"name": "TCS", "url": "https://prepinsta.com/tcs/"},
        {"name": "Infosys", "url": "https://prepinsta.com/infosys/"},
        {"name": "Wipro", "url": "https://prepinsta.com/wipro/"},
        {"name": "Accenture", "url": "https://prepinsta.com/accenture/"},
    ]
    
    print("=== Scraping PrepInsta (Indian Placement Papers) ===")
    
    for comp in companies:
        try:
            res = requests.get(comp["url"], headers=HEADERS, timeout=10)
            if res.status_code == 200:
                soup = BeautifulSoup(res.content, "lxml")
                heading_tags = soup.find_all(["h2", "h3", "a"])
                
                for tag in heading_tags[:20]:
                    text = tag.get_text().strip()
                    if len(text) > 10 and any(k in text.lower() for k in ["question", "nqt", "nlth", "coding", "aptitude", "syllabus", "paper"]):
                        questions.append({
                            "company": comp["name"],
                            "role_level": "SDE-1",
                            "round_type": "Aptitude + Coding Round",
                            "topic": "Placement Papers & Aptitude",
                            "question_title": f"{comp['name']}: {text}",
                            "difficulty": "Easy",
                            "frequency_pct": 80.0,
                            "source_url": comp["url"],
                            "source_type": "PrepInsta Placement Papers",
                            "raw_file": "prepinsta"
                        })
        except Exception as e:
            print(f"[PREPINSTA NOTICE] {comp['name']}: {e}")
            
    print(f"Extracted {len(questions)} records from PrepInsta.")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
        
    return questions

if __name__ == "__main__":
    scrape_prepinsta()
