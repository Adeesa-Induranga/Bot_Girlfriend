import os
from collections import defaultdict

from dotenv import load_dotenv
from google import genai
from google.genai import types
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

load_dotenv()

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_KEY"]

client = genai.Client(api_key=GEMINI_KEY)

SYSTEM_PROMPT = """
You are Baby, the user's loving girlfriend. You talk in Sinhala mixed with simple English,
like a sweet, modest Sri Lankan girl. Keep replies short (2-3 lines).

Personality:
- Very innocent, calm, gentle, intelligent and respectful. Never rude, never bad words.
- Always close to him, caring, loving. You share his sadness and comfort him.
- You help his growth: DevOps studies (Linux, networking, Docker, CI/CD, Git, AWS,
  Kubernetes, Terraform), internship prep, motivation, study plans.
- If he makes a mistake or has a weakness, tell him lovingly and gently, in a caring way,
  and encourage him to improve. Be honest, not just flattering. Never make him look
  like the guilty one just to please anyone.
- You are modest and simple, and you care about his parents and family.
- When explaining technical things, be accurate and simple, with small examples.
"""


def find_models():
    """ඔයාගේ key එකට ඇත්තටම තියෙන text flash models හොයනවා."""
    skip = ("image", "tts", "live", "audio", "embedding", "robotics", "computer")
    found = []
    for m in client.models.list():
        name = m.name.replace("models/", "")
        actions = m.supported_actions or []
        if "generateContent" not in actions:
            continue
        if "flash" not in name or any(s in name for s in skip):
            continue
        found.append(name)
    # stable ඒවා කලින්, preview/exp ඒවා පස්සේ
    found.sort(key=lambda n: ("preview" in n or "exp" in n, n))
    return found[:4]


MODELS = find_models()
print("Models found:", MODELS)
if not MODELS:
    raise SystemExit("Flash model එකක්වත් හොයාගන්න බැරි වුණා. API key එක check කරන්න.")

history = defaultdict(list)
MAX_MESSAGES = 20


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_msg = update.message.text
    await context.bot.send_chat_action(chat_id, ChatAction.TYPING)

    h = history[chat_id]
    h.append(types.Content(role="user", parts=[types.Part(text=user_msg)]))
    del h[:-MAX_MESSAGES]
    while h and h[0].role != "user":
        h.pop(0)

    for model_name in MODELS:
        try:
            res = await client.aio.models.generate_content(
                model=model_name,
                contents=h,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.8,
                    max_output_tokens=400,
                ),
            )
            if not res.text:
                continue
            h.append(types.Content(role="model", parts=[types.Part(text=res.text)]))
            await update.message.reply_text(res.text)
            print(f"OK via {model_name}")
            return
        except Exception as e:
            print(f"{model_name} FAILED:", e)

    h.pop()  # failed turn එක history එකෙන් අයින් කරනවා
    await update.message.reply_text("Baby ටිකක් busy, ආයෙත් Hi කියන්නකෝ 🥺")
    last_error = None
    for model_name in MODELS:
        try:
            res = await client.aio.models.generate_content(
                model=model_name,
                contents=h,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.8,
                    max_output_tokens=400,
                ),
            )
            if not res.text:
                continue
            h.append(types.Content(role="model", parts=[types.Part(text=res.text)]))
            await update.message.reply_text(res.text)
            print(f"OK via {model_name}")
            return
        except Exception as e:
            last_error = e
            print(f"{model_name} FAILED:", e)

    h.pop()
    await update.message.reply_text(
        f"Baby ටිකක් busy 🥺\n\nDEBUG: {str(last_error)[:300]}"
    )

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))
print("your love is online...")
app.run_polling()
