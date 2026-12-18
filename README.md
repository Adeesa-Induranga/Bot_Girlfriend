# Baby – AI Telegram Companion Bot

An asynchronous, Sinhala-speaking AI Telegram chatbot built with Python and Google Gemini API. Designed with a caring persona to chat naturally in Sinhala and simple English while supporting DevOps learning.

## ✨ Features
- **Asynchronous Architecture:** Built with `asyncio` and `python-telegram-bot` so the bot remains responsive while waiting for AI responses.
- **Short-Term Memory:** Remembers the last 20 messages per chat for context-aware conversations.
- **Auto Model Discovery & Fallback:** Automatically detects available Gemini Flash models on startup and seamlessly falls back to the next available model if one fails.
- **Secure Secret Management:** Loads API keys and bot tokens from environment variables via `python-dotenv`.

## 🛠️ Tech Stack
- **Language:** Python 3.x (`asyncio`)
- **Bot Framework:** `python-telegram-bot`
- **AI Engine:** Google Gemini API (`google-genai`)
- **Config:** `python-dotenv`

## 🚀 Getting Started (Local Setup)

1. **Clone the repository**
   ```bash
  git clone https://github.com/Adeesa-Induranga/Bot_Girlfriend.git
cd Bot_Girlfriend
