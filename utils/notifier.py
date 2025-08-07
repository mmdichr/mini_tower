import requests
import re
import json

BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_IDS = ["YOUR_TELEGRAM_CHAT_ID_OR_IDS"]  

def escape_markdown(text):
    if not isinstance(text, str):
        text = str(text)
    return re.sub(r'([_*\[\]()~`>#+\-=|{}.!])', r'\\\1', text)

def send_telegram_message(message, title=None, provider=None, parse_mode="Markdown"):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    if not isinstance(message, str):
        try:
            message = json.dumps(message, indent=2)
        except Exception:
            message = str(message)

    full_message = ""
    if title:
        full_message += f" *{escape_markdown(title)}*\n\n"

    full_message += f"```\n{message}\n```"

    if provider:
        full_message += f"\n\n*Source:* `{escape_markdown(provider)}`"

    success = True
    for chat_id in CHAT_IDS:
        data = {
            "chat_id": chat_id,
            "text": full_message,
            "parse_mode": parse_mode
        }

        try:
            response = requests.post(url, json=data, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f" Telegram error for chat_id {chat_id}: {e}")
            success = False

    return success
