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

def main():
    if not BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN environment variable is missing.", file=sys.stderr)
        sys.exit(1)

    with open("questions.json", "r", encoding="utf-8") as f:
        questions = json.load(f)

    # Rotate deterministically by day of year so NET Psych -> Paper 1 -> GATE alternate daily
    day_index = datetime.now(timezone.utc).timetuple().tm_yday % len(questions)
    item = questions[day_index]

    exam = item.get("exam", "Psych/CogSci")
    year = item.get("year", "PYQ Concept")

    # 1. Send Quiz Poll (Telegram question limit = 300 chars, explanation limit = 200 chars)
    poll_question = f"[{exam} | {year}]\n{item['question']}"[:300]
    poll_payload = {
        "chat_id": CHAT_ID,
        "question": poll_question,
        "options": item["options"],
        "type": "quiz",
        "correct_option_id": item["correct_index"],
        "explanation": item["explanation"][:200],
        "is_anonymous": True,
    }
    send_telegram("sendPoll", poll_payload)

    # 2. Send short follow-up CTA message
    cta_text = (
        f"*{exam}* ({year})\n\n"
        "Preparing for *GATE / UGC-NET Psychology* or *PhD Interviews* (IITs, IISc, NBRC, NIMHANS)?\n"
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
    print(f"Successfully posted [{exam}] question #{day_index + 1} to {CHAT_ID}")

if __name__ == "__main__":
    main()
