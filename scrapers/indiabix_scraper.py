import os
import json
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def scrape_indiabix(output_file="data/raw/indiabix_questions.json"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    questions = []
    
    sections = [
        {"name": "Aptitude", "url": "https://www.indiabix.com/aptitude/questions-and-answers/", "type": "Aptitude Round"},
        {"name": "C Programming", "url": "https://www.indiabix.com/c-programming/questions-and-answers/", "type": "Technical Round"},
        {"name": "Java", "url": "https://www.indiabix.com/java-programming/questions-and-answers/", "type": "Technical Round"},
        {"name": "Database", "url": "https://www.indiabix.com/database/questions-and-answers/", "type": "Technical Round"},
    ]
    
    print("=== Scraping IndiaBix (Aptitude & Technical MCQs) ===")
    
    for sec in sections:
        try:
            res = requests.get(sec["url"], headers=HEADERS, timeout=10)
            if res.status_code == 200:
                soup = BeautifulSoup(res.content, "lxml")
                # Extract question titles/topics
                topic_links = soup.find_all("a", href=True)
                for link in topic_links[:15]:
                    title = link.get_text().strip()
                    href = link["href"]
                    if len(title) > 5 and ("questions" in href or "aptitude" in href or "programming" in href or "database" in href):
                        questions.append({
                            "company": "TCS / Service Companies",
                            "role_level": "SDE-1 / Fresher",
                            "round_type": sec["type"],
                            "topic": sec["name"],
                            "question_title": f"{sec['name']}: {title}",
                            "difficulty": "Easy",
                            "frequency_pct": 60.0,
                            "source_url": href if href.startswith("http") else f"https://www.indiabix.com{href}",
                            "source_type": "IndiaBix MCQs",
                            "raw_file": "indiabix"
                        })
        except Exception as e:
            print(f"[INDIABIX NOTICE] {sec['name']}: {e}")
            
    print(f"Extracted {len(questions)} records from IndiaBix.")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
        
    return questions

if __name__ == "__main__":
    scrape_indiabix()
