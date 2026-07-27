import os
import sys
import zipfile
import io
import requests
import subprocess
from pathlib import Path

# Complete registry of all 38 GitHub repositories from Data Source - Sheet1.csv
GITHUB_REPOS = [
    {
        "name": "leetcode_snehasishroy",
        "repo": "snehasishroy/leetcode-companywise-interview-questions",
        "url": "https://github.com/snehasishroy/leetcode-companywise-interview-questions",
        "category": "DSA/Coding - LeetCode Company-wise CSVs"
    },
    {
        "name": "leetcode_liquidslr",
        "repo": "liquidslr/leetcode-company-wise-problems",
        "url": "https://github.com/liquidslr/leetcode-company-wise-problems",
        "category": "DSA/Coding - 30/60/90 Days Filters"
    },
    {
        "name": "leetcode_krishnadey30",
        "repo": "krishnadey30/LeetCode-Questions-CompanyWise",
        "url": "https://github.com/krishnadey30/LeetCode-Questions-CompanyWise",
        "category": "DSA/Coding - Frequency Sorted"
    },
    {
        "name": "leetcode_faizi_alpha",
        "repo": "Faizi-alpha/LeetCode-CompanyWise-Problems",
        "url": "https://github.com/Faizi-alpha/LeetCode-CompanyWise-Problems",
        "category": "LeetCode PDF / Company Wise Problems"
    },
    {
        "name": "aptitude_rohanmistry231",
        "repo": "rohanmistry231/CSE-Aptitude-Test-Practice-Hub",
        "url": "https://github.com/rohanmistry231/CSE-Aptitude-Test-Practice-Hub",
        "category": "CSE Aptitude 6000+ Questions"
    },
    {
        "name": "aptitude_subhadipsinha",
        "repo": "subhadipsinha722133/Aptitude-and-Reasoning-Syllabus-for-All-Companies",
        "url": "https://github.com/subhadipsinha722133/Aptitude-and-Reasoning-Syllabus-for-All-Companies",
        "category": "Aptitude Syllabus All Companies"
    },
    {
        "name": "service_rubanthilak",
        "repo": "rubanthilak/placement-prep-handbook",
        "url": "https://github.com/rubanthilak/placement-prep-handbook",
        "category": "TCS + Infosys Placement Handbook"
    },
    {
        "name": "service_packetprep",
        "repo": "packetprep/coding-questions",
        "url": "https://github.com/packetprep/coding-questions",
        "category": "TCS + AMCAT Coding Questions"
    },
    {
        "name": "awesome_dopplerhq",
        "repo": "DopplerHQ/awesome-interview-questions",
        "url": "https://github.com/DopplerHQ/awesome-interview-questions",
        "category": "Awesome Interview Questions by Tech"
    },
    {
        "name": "coding_jwasham",
        "repo": "jwasham/coding-interview-university",
        "url": "https://github.com/jwasham/coding-interview-university",
        "category": "Coding Interview University"
    },
    {
        "name": "hr_ashishps1",
        "repo": "ashishps1/awesome-behavioral-interviews",
        "url": "https://github.com/ashishps1/awesome-behavioral-interviews",
        "category": "Awesome Behavioral Interviews"
    },
    {
        "name": "hr_gregorojstersek",
        "repo": "gregorojstersek/behavioral-interview-list-of-questions",
        "url": "https://github.com/gregorojstersek/behavioral-interview-list-of-questions",
        "category": "Behavioral Questions List"
    },
    {
        "name": "hld_ashishps1",
        "repo": "ashishps1/awesome-system-design-resources",
        "url": "https://github.com/ashishps1/awesome-system-design-resources",
        "category": "Awesome System Design Resources"
    },
    {
        "name": "hld_donnemartin",
        "repo": "donnemartin/system-design-primer",
        "url": "https://github.com/donnemartin/system-design-primer",
        "category": "System Design Primer"
    },
    {
        "name": "interviews_kdn251",
        "repo": "kdn251/interviews",
        "url": "https://github.com/kdn251/interviews",
        "category": "Interviews Repo with Solutions"
    },
    {
        "name": "hr_lakhankumawat",
        "repo": "Lakhankumawat/HR-Interview-Preparation-Resources",
        "url": "https://github.com/Lakhankumawat/HR-Interview-Preparation-Resources",
        "category": "HR Interview Resources"
    },
    {
        "name": "faang_ombharatiya",
        "repo": "ombharatiya/FAANG-Coding-Interview-Questions",
        "url": "https://github.com/ombharatiya/FAANG-Coding-Interview-Questions",
        "category": "FAANG Coding Questions"
    },
    {
        "name": "dsa_ankushchimnani",
        "repo": "ankushchimnani/DSA-Must-Do-Questions",
        "url": "https://github.com/ankushchimnani/DSA-Must-Do-Questions",
        "category": "DSA Must-Do with Editorials"
    },
    {
        "name": "dsa_sachuverma",
        "repo": "sachuverma/DataStructures-Algorithms",
        "url": "https://github.com/sachuverma/DataStructures-Algorithms",
        "category": "DSA Resources + Theory + Questions"
    },
    {
        "name": "lld_prasadgujar",
        "repo": "prasadgujar/low-level-design-primer",
        "url": "https://github.com/prasadgujar/low-level-design-primer",
        "category": "Low Level Design Primer"
    },
    {
        "name": "js_greatfrontend",
        "repo": "greatfrontend/top-javascript-interview-questions",
        "url": "https://github.com/greatfrontend/top-javascript-interview-questions",
        "category": "JavaScript Interview Questions 2026"
    },
    {
        "name": "react_sudheerj",
        "repo": "sudheerj/reactjs-interview-questions",
        "url": "https://github.com/sudheerj/reactjs-interview-questions",
        "category": "ReactJS 500+ Interview Questions"
    },
    {
        "name": "react_devinterview",
        "repo": "Devinterview-io/react-interview-questions",
        "url": "https://github.com/Devinterview-io/react-interview-questions",
        "category": "ReactJS Interview Questions 2026"
    },
    {
        "name": "react_narendrakoya",
        "repo": "NarendraKoya999/React.js-Interview-Questions-List",
        "url": "https://github.com/NarendraKoya999/React.js-Interview-Questions-List",
        "category": "ReactJS Interview Questions List"
    },
    {
        "name": "frontend_yangshun",
        "repo": "yangshun/front-end-interview-handbook",
        "url": "https://github.com/yangshun/front-end-interview-handbook",
        "category": "Frontend Interview Handbook"
    },
    {
        "name": "frontend_saranpariyar",
        "repo": "Saran-pariyar/100_Days_Of_Frontend_Interview_Questions",
        "url": "https://github.com/Saran-pariyar/100_Days_Of_Frontend_Interview_Questions",
        "category": "500 Frontend Questions HTML CSS JS React"
    },
    {
        "name": "frontend_ghoshsuman",
        "repo": "ghoshsuman845/frontend-interview-preparation-kit",
        "url": "https://github.com/ghoshsuman845/frontend-interview-preparation-kit",
        "category": "Frontend Interview Prep Kit"
    },
    {
        "name": "frontend_devtools_tech",
        "repo": "Devtools-Tech-Team/front-end-interview-questions",
        "url": "https://github.com/Devtools-Tech-Team/front-end-interview-questions",
        "category": "Top 200+ Frontend Questions by Companies"
    },
    {
        "name": "fullstack_rohanpaul",
        "repo": "rohan-paul/Awesome-JavaScript-Interviews",
        "url": "https://github.com/rohan-paul/Awesome-JavaScript-Interviews",
        "category": "JavaScript + React + Node + MongoDB Fullstack"
    },
    {
        "name": "node_ajay_jagtap",
        "repo": "ajay-jagtap/nodejs-interview-questions",
        "url": "https://github.com/ajay-jagtap/nodejs-interview-questions",
        "category": "NodeJS Interview Questions"
    },
    {
        "name": "backend_gauthamjm007",
        "repo": "Gauthamjm007/Backend-NodeJS-Golang-Interview_QA",
        "url": "https://github.com/Gauthamjm007/Backend-NodeJS-Golang-Interview_QA",
        "category": "Backend NodeJS Golang QA"
    },
    {
        "name": "express_devinterview",
        "repo": "Devinterview-io/express-interview-questions",
        "url": "https://github.com/Devinterview-io/express-interview-questions",
        "category": "ExpressJS Interview Questions"
    },
    {
        "name": "core_cs_workattech",
        "repo": "workattech/core-cs-os-networks-dbms",
        "url": "https://github.com/workattech/core-cs-os-networks-dbms",
        "category": "Core CS - OS Networks DBMS"
    },
    {
        "name": "sql_xoraus",
        "repo": "xoraus/CrackingTheSQLInterview",
        "url": "https://github.com/xoraus/CrackingTheSQLInterview",
        "category": "Cracking The SQL Interview"
    },
    {
        "name": "cs_avinash201199",
        "repo": "avinash201199/Interviews-Resources",
        "url": "https://github.com/avinash201199/Interviews-Resources",
        "category": "All CS Subjects One Repo"
    },
    {
        "name": "awesome_cshenoy",
        "repo": "cshenoy/awesome-interviews",
        "url": "https://github.com/cshenoy/awesome-interviews",
        "category": "Awesome Interviews All Technologies"
    },
    {
        "name": "ml_andrewekhalel",
        "repo": "andrewekhalel/MLQuestions",
        "url": "https://github.com/andrewekhalel/MLQuestions",
        "category": "ML Interview Questions"
    },
    {
        "name": "ai_boltzmannentropy",
        "repo": "BoltzmannEntropy/interviews.ai",
        "url": "https://github.com/BoltzmannEntropy/interviews.ai",
        "category": "Deep Learning Interview Questions"
    }
]

def download_github_repo(repo_info, target_base_dir):
    name = repo_info["name"]
    repo = repo_info["repo"]
    url = repo_info["url"]
    
    target_dir = os.path.join(target_base_dir, name)
    if os.path.exists(target_dir) and len(os.listdir(target_dir)) > 0:
        print(f"[SKIP] Repository '{name}' already exists at {target_dir}")
        return target_dir

    os.makedirs(target_dir, exist_ok=True)

    # Try downloading ZIP archive for speed
    branches = ["main", "master"]
    downloaded = False
    
    for branch in branches:
        zip_url = f"https://github.com/{repo}/archive/refs/heads/{branch}.zip"
        print(f"[DOWNLOADING] {name} from {zip_url}...")
        try:
            res = requests.get(zip_url, timeout=30)
            if res.status_code == 200:
                with zipfile.ZipFile(io.BytesIO(res.content)) as z:
                    for member in z.infolist():
                        parts = Path(member.filename).parts
                        if len(parts) > 1:
                            target_path = os.path.join(target_dir, *parts[1:])
                            if member.is_dir():
                                os.makedirs(target_path, exist_ok=True)
                            else:
                                os.makedirs(os.path.dirname(target_path), exist_ok=True)
                                with z.open(member) as source, open(target_path, "wb") as target:
                                    target.write(source.read())
                downloaded = True
                print(f"[SUCCESS] Downloaded & unzipped '{name}'")
                break
        except Exception as e:
            print(f"[ZIP FAIL] {name} branch {branch}: {e}")

    if not downloaded:
        print(f"[GIT CLONE FALLBACK] Cloning {url} into {target_dir}...")
        try:
            subprocess.run(["git", "clone", "--depth", "1", url, target_dir], check=True)
            downloaded = True
            print(f"[SUCCESS] Cloned '{name}' via Git")
        except Exception as e:
            print(f"[ERROR] Failed to clone {url}: {e}")

    return target_dir if downloaded else None

def download_all_repos(output_dir="data/github_repos"):
    os.makedirs(output_dir, exist_ok=True)
    results = {}
    print(f"=== Starting Download of {len(GITHUB_REPOS)} GitHub Repositories ===")
    for item in GITHUB_REPOS:
        path = download_github_repo(item, output_dir)
        results[item["name"]] = path
    print("=== GitHub Repositories Download Complete ===")
    return results

if __name__ == "__main__":
    download_all_repos()
