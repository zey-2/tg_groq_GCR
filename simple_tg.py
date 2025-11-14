# A Telegram bot integrated with Groq using FastAPI webhooks for Google Cloud Run.
# Make sure you have the required libraries installed:
# pip install fastapi uvicorn httpx groq python-dotenv

import os
import logging
from dotenv import load_dotenv
from groq import Groq
from fastapi import FastAPI, Request
import httpx

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Load environment variables from .env file (for local development)
# On Google Cloud Run, environment variables are set via gcloud command
if os.path.exists("./.env"):
    load_dotenv("./.env")

# Get API keys from environment variables
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")  # e.g., https://your-cloud-run-service.a.run.app/webhook

if not TELEGRAM_TOKEN or not GROQ_API_KEY:
    raise ValueError("Please set TELEGRAM_BOT_TOKEN and GROQ_API_KEY in your environment variables")

# Initialize Groq client
groq_client = Groq(api_key=GROQ_API_KEY)

# Telegram API base URL
BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

# Create FastAPI app
app = FastAPI()

async def send_telegram_message(chat_id: int, text: str, parse_mode: str = None) -> None:
    """Send a message to a Telegram chat."""
    payload = {
        "chat_id": chat_id,
        "text": text
    }
    if parse_mode:
        payload["parse_mode"] = parse_mode
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{BASE_URL}/sendMessage", json=payload, timeout=30.0)
            response.raise_for_status()
        except Exception as e:
            logger.error(f"Error sending message: {e}")

async def send_long_message(chat_id: int, text: str, max_length: int = 4096) -> None:
    """Split and send long messages in chunks to avoid Telegram's message length limit."""
    for i in range(0, len(text), max_length):
        chunk = text[i:i + max_length]
        await send_telegram_message(chat_id, chunk, parse_mode='Markdown')

async def handle_start_command(chat_id: int) -> None:
    """Handle the /start command."""
    await send_telegram_message(
        chat_id,
        'Hi! I am a bot that uses Groq to answer your questions. Send me a message!'
    )

async def handle_text_message(chat_id: int, user_message: str) -> None:
    """Handle incoming text messages and get a response from Groq."""
    logger.info(f"Received message from {chat_id}: {user_message}")

    try:
        # Send the user's message to Groq
        completion = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",  # You can change the model
            messages=[
                {
                    "role": "user",
                    "content": user_message,
                }
            ],
        )
        groq_response = completion.choices[0].message.content
        logger.info(f"Groq response: {groq_response}")
        
        # Send the response, splitting into chunks if necessary
        await send_long_message(chat_id, groq_response)

    except Exception as e:
        logger.error(f"Error calling Groq API: {e}")
        await send_telegram_message(chat_id, "Sorry, I encountered an error processing your request.")

@app.post("/webhook")
async def webhook(request: Request):
    """Handle incoming webhook updates from Telegram."""
    try:
        data = await request.json()
        logger.info(f"Received update: {data}")
        
        # Check if the update contains a message
        if "message" not in data:
            return {"ok": True}
        
        message = data["message"]
        chat_id = message["chat"]["id"]
        
        # Handle /start command
        if "text" in message and message["text"] == "/start":
            await handle_start_command(chat_id)
        # Handle regular text messages
        elif "text" in message:
            text = message["text"]
            await handle_text_message(chat_id, text)
        
        return {"ok": True}
    
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        return {"ok": False, "error": str(e)}

@app.get("/")
def home():
    """Health check endpoint."""
    return {"status": "running", "message": "Telegram bot webhook is active"}

@app.get("/set_webhook")
async def set_webhook():
    """Set the webhook URL for the Telegram bot."""
    if not WEBHOOK_URL:
        return {"ok": False, "error": "WEBHOOK_URL not set in environment variables"}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/setWebhook",
                json={"url": WEBHOOK_URL},
                timeout=30.0
            )
            result = response.json()
            logger.info(f"Webhook set result: {result}")
            return result
        except Exception as e:
            logger.error(f"Error setting webhook: {e}")
            return {"ok": False, "error": str(e)}

@app.get("/webhook_info")
async def webhook_info():
    """Get current webhook information."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/getWebhookInfo", timeout=30.0)
            result = response.json()
            return result
        except Exception as e:
            logger.error(f"Error getting webhook info: {e}")
            return {"ok": False, "error": str(e)}

if __name__ == '__main__':
    import uvicorn
    port = int(os.getenv("PORT", 8080))  # Google Cloud Run uses port 8080 by default
    logger.info(f"Starting webhook server on port {port}...")
    uvicorn.run(app, host="0.0.0.0", port=port)
