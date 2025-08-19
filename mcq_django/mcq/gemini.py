import os
import google.generativeai as genai

GEN_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
API_KEY = os.getenv("GOOGLE_API_KEY")

genai.configure(api_key=API_KEY)

PROMPT_TEMPLATE = (
    "You are an expert MCQ generator. From the following study text, create {n} MCQs. "
    "Each question must have exactly four options labeled A, B, C, D and indicate the correct option letter. "
    "Return JSON with a list 'questions' where each item is {{'q': str, 'A': str, 'B': str, 'C': str, 'D': str, 'answer': 'A'/'B'/'C'/'D'}}.\n\n"
    "STUDY TEXT:\n{content}"
)


def generate_mcqs(content: str, n: int = 10) -> list[dict]:
    prompt = PROMPT_TEMPLATE.format(n=n, content=content[:12000])  # keep under model limits
    response = genai.GenerativeModel(GEN_MODEL).generate_content(prompt)
    # Gemini may return text; parse JSON robustly
    text = response.text
    import json, re

    # Try to extract the outermost JSON block
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("Model did not return JSON. Raw: " + text[:400])

    data = json.loads(match.group(0))
    questions = data.get("questions", [])

    # normalize keys
    norm = []
    for item in questions:
        norm.append({
            "q": item.get("q") or item.get("question") or "",
            "A": item.get("A") or item.get("option_a") or "",
            "B": item.get("B") or item.get("option_b") or "",
            "C": item.get("C") or item.get("option_c") or "",
            "D": item.get("D") or item.get("option_d") or "",
            "answer": (item.get("answer") or item.get("correct") or "A").strip().upper()[0],
        })
    return norm