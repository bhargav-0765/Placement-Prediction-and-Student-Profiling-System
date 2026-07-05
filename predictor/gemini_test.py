import os
import json
import random
import uuid
import google.generativeai as genai

from dotenv import load_dotenv

def get_api_key():
    load_dotenv()
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        genai.configure(api_key=key)
    return key

def generate_aptitude_test():
    """Generates 15 Aptitude questions (5 Quant, 5 Logical, 5 Verbal)"""
    api_key = get_api_key()
    if not api_key:
        print("Fallback triggered: API key not found")
        return _fallback_aptitude()
        
    model = genai.GenerativeModel('gemini-flash-lite-latest')
    
    quant_topics = ["percentages", "time and work", "speed, distance and time", "probability", "simple and compound interest", "profit and loss", "ratios and proportions", "averages", "permutations and combinations"]
    logical_topics = ["syllogisms", "number and letter series", "blood relations", "coding and decoding", "seating arrangement", "direction sense test", "data sufficiency", "analogies"]
    verbal_topics = ["synonyms and antonyms", "sentence correction", "idioms and phrases", "prepositions", "conjunctions", "active and passive voice", "analogies"]
    
    selected_quant = random.sample(quant_topics, min(len(quant_topics), 3))
    selected_logical = random.sample(logical_topics, min(len(logical_topics), 3))
    selected_verbal = random.sample(verbal_topics, min(len(verbal_topics), 3))
    
    salt = uuid.uuid4().hex[:8]
    
    prompt = f"""
    Generate a 15-question multiple choice Aptitude test. Respond FAST. Keep questions concise.
    To ensure variety, focus the questions on these randomized sub-topics:
    - Quantitative (5 questions, category: "Quantitative"): focus on {", ".join(selected_quant)}
    - Logical Reasoning (5 questions, category: "Logical"): focus on {", ".join(selected_logical)}
    - Verbal Ability (5 questions, category: "Verbal"): focus on {", ".join(selected_verbal)}
    
    Random seed/salt: {salt}. Please vary the scenarios and question values so they are completely unique.
    
    Return the response STRICTLY as a JSON array of objects.
    Each object must have the following keys:
    - "id": a unique integer from 1 to 15
    - "category": the exact category string
    - "question": the text of the question
    - "options": an array of exactly 4 strings representing the choices
    - "answer": the exact string of the correct option
    """
    try:
        response = model.generate_content(prompt, generation_config={"temperature": 0.7})
        text = response.text.strip()
        if text.startswith("```json"): text = text[7:]
        if text.startswith("```"): text = text[3:]
        if text.endswith("```"): text = text[:-3]
        return json.loads(text)
    except Exception as e:
        print(f"Error generating aptitude questions: {e}")
        return _fallback_aptitude()

def generate_technical_test():
    """Generates 20 Technical questions (4 DBMS, 4 OS, 4 CN, 4 OOPs, 4 Coding)"""
    api_key = get_api_key()
    if not api_key:
        print("Fallback triggered: API key not found")
        return _fallback_technical()
        
    model = genai.GenerativeModel('gemini-flash-lite-latest')
    
    dbms_topics = ["SQL Joins and Queries", "Normalization (1NF, 2NF, 3NF, BCNF)", "ACID properties and Transactions", "Indexing and Hashing", "Relational Algebra", "NoSQL databases vs Relational"]
    os_topics = ["CPU Scheduling algorithms", "Deadlocks prevention and detection", "Page replacement algorithms", "Processes vs Threads", "Virtual memory and Paging", "Semaphores and Mutexes", "File Systems"]
    cn_topics = ["TCP/IP and OSI model layers", "IPv4 and IPv6 addressing", "HTTP, HTTPS, FTP, DNS protocols", "Routing algorithms", "Subnetting", "TCP 3-way handshake"]
    oops_topics = ["Polymorphism (overloading/overriding)", "Inheritance types", "Encapsulation and Abstraction", "Interfaces vs Abstract Classes", "SOLID design principles", "Common Design Patterns"]
    coding_topics = ["Arrays and Strings manipulation", "Linked Lists", "Trees (BST, Binary Tree traversals)", "Binary Search", "Sorting algorithms (Quick, Merge, Bubble)", "Hash Maps and Hash Sets", "Recursion and Stack", "Greedy algorithms", "Basic Dynamic Programming"]
    
    selected_dbms = random.sample(dbms_topics, min(len(dbms_topics), 2))
    selected_os = random.sample(os_topics, min(len(os_topics), 2))
    selected_cn = random.sample(cn_topics, min(len(cn_topics), 2))
    selected_oops = random.sample(oops_topics, min(len(oops_topics), 2))
    selected_coding = random.sample(coding_topics, min(len(coding_topics), 2))
    
    salt = uuid.uuid4().hex[:8]
    
    prompt = f"""
    Generate a 20-question multiple choice Technical test. Respond FAST. Keep questions concise.
    To ensure variety, focus the questions on these randomized sub-topics:
    - DBMS (4 questions, category: "DBMS"): focus on {", ".join(selected_dbms)}
    - Operating Systems (4 questions, category: "OS"): focus on {", ".join(selected_os)}
    - Computer Networks (4 questions, category: "CN"): focus on {", ".join(selected_cn)}
    - Object Oriented Programming (4 questions, category: "OOPs"): focus on {", ".join(selected_oops)}
    - Coding/Data Structures (4 questions, category: "Coding"): focus on {", ".join(selected_coding)}
    
    Random seed/salt: {salt}. Please vary the scenarios and question values so they are completely unique.
    
    Return the response STRICTLY as a JSON array of objects.
    Each object must have the following keys:
    - "id": a unique integer from 1 to 20
    - "category": the exact category string
    - "question": the text of the question
    - "options": an array of exactly 4 strings representing the choices
    - "answer": the exact string of the correct option
    """
    try:
        response = model.generate_content(prompt, generation_config={"temperature": 0.7})
        text = response.text.strip()
        if text.startswith("```json"): text = text[7:]
        if text.startswith("```"): text = text[3:]
        if text.endswith("```"): text = text[:-3]
        return json.loads(text)
    except Exception as e:
        print(f"Error generating technical questions: {e}")
        return _fallback_technical()

def _fallback_aptitude():
    # Simple fallback returning 15 dummy questions
    categories = ["Quantitative", "Logical", "Verbal"]
    questions = []
    for i in range(15):
        cat = categories[i // 5]
        questions.append({
            "id": i+1,
            "category": cat,
            "question": f"Dummy {cat} Question {i+1}",
            "options": ["A", "B", "C", "D"],
            "answer": "A"
        })
    return questions

def _fallback_technical():
    # Simple fallback returning 20 dummy questions
    categories = ["DBMS", "OS", "CN", "OOPs", "Coding"]
    questions = []
    for i in range(20):
        cat = categories[i // 4]
        questions.append({
            "id": i+1,
            "category": cat,
            "question": f"Dummy {cat} Question {i+1}",
            "options": ["A", "B", "C", "D"],
            "answer": "A"
        })
    return questions
