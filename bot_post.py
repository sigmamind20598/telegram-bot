import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "@sigmamindlab").strip()
SITE_URL = "https://sigmamind.vercel.app/"

def send_telegram(method: str, payload: dict) -> dict:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def post_quiz(item: dict, label: str):
    exam = item.get("exam", "Psych/CogSci")
    year = item.get("year", "PYQ Concept")
    poll_question = f"[{label} | {exam} | {year}]\n{item['question']}"[:300]
    send_telegram(
        "sendPoll",
        {
            "chat_id": CHAT_ID,
            "question": poll_question,
            "options": item["options"],
            "type": "quiz",
            "correct_option_id": item["correct_index"],
            "explanation": item["explanation"][:200],
            "is_anonymous": True,
        },
    )

def main():
    if not BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN environment variable is missing.", file=sys.stderr)
        sys.exit(1)

    with open("questions.json", "r", encoding="utf-8") as f:
        questions = json.load(f)

    # Use GitHub Actions run_number (increments every run, zero repeats even on same day!)
    # Falls back to day-of-year when run locally
    run_env = os.environ.get("GITHUB_RUN_NUMBER", "").strip()
    step = int(run_env) if run_env.isdigit() else datetime.now(timezone.utc).timetuple().tm_yday
    idx1 = (step * 2) % len(questions)
    idx2 = (step * 2 + 1) % len(questions)

    post_quiz(questions[idx1], "Q1")
    post_quiz(questions[idx2], "Q2")

    cta_text = (
        "Today's 2 quizzes are live! Preparing for *GATE / UGC-NET Psychology* or *PhD Interviews* (IITs, IISc, NBRC, NIMHANS)?\n\n"
        "• Faculty Mapping & Research News\n"
        "• Proposal Reviews & 1:1 Mock Interviews\n\n"
        f"Explore SigmaMind: {SITE_URL}"
    )
    send_telegram(
        "sendMessage",
        {
            "chat_id": CHAT_ID,
            "text": cta_text,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        },
    )
    print(f"Successfully posted Q#{idx1 + 1} and Q#{idx2 + 1} to {CHAT_ID}")

if __name__ == "__main__":
    main()
