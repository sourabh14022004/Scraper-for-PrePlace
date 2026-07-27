import re

COMPANY_MAPPING = {
    "amazon": "Amazon",
    "google": "Google",
    "microsoft": "Microsoft",
    "flipkart": "Flipkart",
    "zomato": "Zomato",
    "swiggy": "Swiggy",
    "razorpay": "Razorpay",
    "zepto": "Zepto",
    "meesho": "Meesho",
    "paytm": "Paytm",
    "tcs": "TCS",
    "infosys": "Infosys",
    "wipro": "Wipro",
    "accenture": "Accenture",
    "adobe": "Adobe",
    "goldman": "Goldman Sachs",
    "uber": "Uber",
    "meta": "Meta / Facebook",
    "facebook": "Meta / Facebook",
    "apple": "Apple",
    "netflix": "Netflix",
    "atlassian": "Atlassian",
    "phonepe": "PhonePe",
    "intuit": "Intuit",
    "salesforce": "Salesforce",
    "oracle": "Oracle",
    "walmart": "Walmart",
    "zoho": "Zoho",
    "cognizant": "Cognizant / CTS",
    "capgemini": "Capgemini",
    "ibm": "IBM"
}

TOPIC_MAPPING = {
    "array": "Arrays & Strings",
    "string": "Arrays & Strings",
    "hash": "Hash Tables & Maps",
    "map": "Hash Tables & Maps",
    "dp": "Dynamic Programming",
    "dynamic programming": "Dynamic Programming",
    "tree": "Trees & Graphs",
    "graph": "Trees & Graphs",
    "binary search": "Binary Search",
    "search": "Searching & Sorting",
    "sort": "Searching & Sorting",
    "stack": "Stacks & Queues",
    "queue": "Stacks & Queues",
    "linked list": "Linked Lists",
    "heap": "Heaps & Priority Queues",
    "recursion": "Recursion & Backtracking",
    "backtracking": "Recursion & Backtracking",
    "greedy": "Greedy Algorithms",
    "system design": "System Design (HLD)",
    "hld": "System Design (HLD)",
    "lld": "Low Level Design (LLD)",
    "low level design": "Low Level Design (LLD)",
    "object oriented": "Low Level Design (LLD)",
    "oops": "Low Level Design (LLD)",
    "oop": "Low Level Design (LLD)",
    "sql": "SQL & Databases",
    "dbms": "SQL & Databases",
    "database": "SQL & Databases",
    "os": "Operating Systems",
    "operating system": "Operating Systems",
    "network": "Computer Networks",
    "react": "ReactJS & Frontend",
    "frontend": "ReactJS & Frontend",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "node": "NodeJS & Backend",
    "backend": "NodeJS & Backend",
    "hr": "HR & Behavioral",
    "behavioral": "HR & Behavioral",
    "aptitude": "Aptitude & Reasoning",
    "quant": "Aptitude & Reasoning",
    "logical": "Aptitude & Reasoning",
    "ml": "Machine Learning & AI",
    "ai": "Machine Learning & AI"
}

def normalize_company(raw_name):
    if not raw_name:
        return "General Tech Company"
    clean = str(raw_name).strip().lower()
    for key, val in COMPANY_MAPPING.items():
        if key in clean:
            return val
    return str(raw_name).strip().title()

def normalize_topic(raw_topic):
    if not raw_topic:
        return "DSA & Problem Solving"
    clean = str(raw_topic).strip().lower()
    for key, val in TOPIC_MAPPING.items():
        if key in clean:
            return val
    return str(raw_topic).strip().title()

def normalize_difficulty(raw_diff):
    if not raw_diff:
        return "Medium"
    clean = str(raw_diff).strip().capitalize()
    if clean in ["Easy", "Medium", "Hard"]:
        return clean
    if "easy" in str(raw_diff).lower():
        return "Easy"
    if "hard" in str(raw_diff).lower():
        return "Hard"
    return "Medium"

def normalize_round_type(raw_round):
    if not raw_round:
        return "Coding Round"
    clean = str(raw_round).strip().lower()
    if "coding" in clean or "dsa" in clean or "cp" in clean:
        return "Coding Round"
    if "system design" in clean or "hld" in clean:
        return "System Design Round"
    if "lld" in clean or "object" in clean:
        return "Low Level Design Round"
    if "hr" in clean or "behavioral" in clean:
        return "HR & Behavioral Round"
    if "aptitude" in clean or "mcq" in clean:
        return "Aptitude Round"
    return "Technical Round"
