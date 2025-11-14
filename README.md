# Simple Telegram Bot with Groq Integration

This is a simple Telegram bot that uses the Groq API to answer questions. Deployed on Google Cloud Run.

## Prerequisites

- Python 3.13+
- A Telegram Bot Token
- A Groq API Key

## Getting a Telegram Bot Token

Open Telegram:

On your phone → open the Telegram app.

On your computer → open Telegram Desktop.

Or, in your browser, go to https://web.telegram.org/

Find BotFather:

In the Telegram search bar, type @BotFather.

The correct one has a blue checkmark (official account).

Start the chat:

Click Start (or send /start).

Create a new bot:

Send /newbot.

BotFather will ask for:

A name (display name shown to users).

A username (must end with bot, e.g., xxxx_bot).

Get your token:

BotFather will reply with a message of your token.

## Deployment

This bot is designed to be deployed on Google Cloud Run using Docker. See `DEPLOYMENT.md` for the full guide, but the flow implemented here was:

1. Build and push the Docker image to Container Registry (or Artifact Registry):

```bash
docker build -t gcr.io/YOUR_PROJECT_ID/telegram-groq-bot .
docker push gcr.io/YOUR_PROJECT_ID/telegram-groq-bot
```

2. Deploy to Cloud Run and inject the required environment variables (replace the placeholders with your values):

```bash
gcloud run deploy telegram-groq-bot \
    --image gcr.io/YOUR_PROJECT_ID/telegram-groq-bot \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars "TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_TOKEN,GROQ_API_KEY=YOUR_GROQ_KEY,WEBHOOK_URL=https://YOUR_SERVICE_URL/webhook" \
    --port 8080
```

3. Once Cloud Run returns a service URL (e.g., `https://telegram-groq-bot-1234.uc.a.run.app`), update the webhook configuration directly from Telegram:

```bash
curl -X POST "https://api.telegram.org/bot<YOUR_TOKEN>/setWebhook" \
    -H "Content-Type: application/json" \
    -d '{"url": "https://YOUR_SERVICE_URL/webhook"}'
```

4. Optionally verify deployment health and logs:

```bash
gcloud run services describe telegram-groq-bot --region us-central1
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=telegram-groq-bot" --limit=10 --format="table(timestamp,severity,textPayload)"
```

The hook now points to Cloud Run, which avoids the DNS filtering issue encountered on Hugging Face Spaces.

## Local Development

1.  **Clone the repository:**

    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Create a Conda environment:**

    ```bash
    conda env create -f environment.yml
    conda activate tg_simple
    ```

3.  **Create a `.env` file:**

    Create a file named `.env` in the root of the project and add your API keys:

    ```
    TELEGRAM_BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
    GROQ_API_KEY="YOUR_GROQ_API_KEY"
    WEBHOOK_URL="http://localhost:8080/webhook"  # For local testing
    ```

4.  **Run the bot:**

    ```bash
    python simple_tg.py
    ```

## Usage

- Start a chat with your bot on Telegram.
- Send the `/start` command.
- Send any message to the bot, and it will respond with an answer from the Groq API.

## Google Cloud Run Deployment Guide

This guide explains how to deploy the Telegram Bot to Google Cloud Run using Docker and webhooks.

### Prerequisites

- A Google Cloud account (https://cloud.google.com/)
- Google Cloud CLI installed (https://cloud.google.com/sdk/docs/install)
- A Telegram Bot Token (from @BotFather)
- A Groq API Key
- Docker installed locally (for testing)

### Deployment Steps

#### 1. Set Up Google Cloud Project

1. Go to https://console.cloud.google.com/
2. Create a new project or select an existing one
3. Enable the Cloud Run API: APIs & Services → Library → Search for "Cloud Run" → Enable
4. Enable Container Registry API if you plan to use gcr.io

#### 2. Authenticate and Configure gcloud

```bash
# Authenticate with Google Cloud
gcloud auth login

# Set your project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

#### 3. Build and Push Docker Image

```bash
# Build the Docker image
docker build -t gcr.io/YOUR_PROJECT_ID/telegram-groq-bot .

# Push to Google Container Registry
docker push gcr.io/YOUR_PROJECT_ID/telegram-groq-bot
```

#### 4. Deploy to Cloud Run

```bash
# Deploy to Cloud Run
gcloud run deploy telegram-groq-bot \
  --image gcr.io/YOUR_PROJECT_ID/telegram-groq-bot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_TOKEN,GROQ_API_KEY=YOUR_GROQ_KEY,WEBHOOK_URL=https://YOUR_SERVICE_URL/webhook" \
  --port 8080
```

**Important:** Replace the following:

- `YOUR_PROJECT_ID`: Your Google Cloud project ID
- `YOUR_TELEGRAM_TOKEN`: Your bot token from @BotFather
- `YOUR_GROQ_KEY`: Your Groq API key
- `YOUR_SERVICE_URL`: The URL provided by Cloud Run after deployment

#### 5. Set Up the Webhook

After deployment, Cloud Run will provide a service URL (e.g., `https://telegram-groq-bot-abc123-uc.a.run.app`).

1. Update the `WEBHOOK_URL` environment variable with your service URL + `/webhook`
2. Redeploy or update the service:

```bash
gcloud run services update telegram-groq-bot \
  --set-env-vars "WEBHOOK_URL=https://YOUR_SERVICE_URL/webhook"
```

3. Alternatively, visit `https://YOUR_SERVICE_URL/set_webhook` to configure the webhook
4. Verify by visiting `https://YOUR_SERVICE_URL/webhook_info`

#### 7. Verify and monitor

Use the following commands to confirm that Cloud Run is healthy and the webhook is set correctly:

```bash
gcloud run services describe telegram-groq-bot --region us-central1
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=telegram-groq-bot" --limit=20 --format="table(timestamp,severity,textPayload)"
curl https://api.telegram.org/bot<YOUR_TOKEN>/getWebhookInfo
```

If you're using PowerShell, replace the last command with:

```powershell
Invoke-WebRequest -Method GET -Uri "https://api.telegram.org/bot<YOUR_TOKEN>/getWebhookInfo" | Select-Object -ExpandProperty Content | ConvertFrom-Json
```

#### 6. Manual Webhook Setup (Alternative)

You can set the webhook manually using curl:

```bash
curl -X POST https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook \
  -H "Content-Type: application/json" \
  -d '{"url": "https://YOUR_SERVICE_URL/webhook"}'
```

### API Endpoints

The deployed service provides several endpoints:

- `GET /` - Health check endpoint (returns bot status)
- `POST /webhook` - Receives updates from Telegram
- `GET /set_webhook` - Sets the webhook URL in Telegram
- `GET /webhook_info` - Gets current webhook information

### Testing

Once deployed, test your bot by:

1. Opening Telegram
2. Searching for your bot
3. Sending `/start` command
4. Sending a message to test the Groq integration

### Troubleshooting

#### Bot not responding

- Check Cloud Run logs: `gcloud logs read --service=telegram-groq-bot`
- Verify environment variables are set correctly
- Ensure webhook URL is accessible and uses HTTPS
- Check that your Telegram token and Groq API key are valid

#### Webhook not receiving updates

- Verify webhook is set: `curl https://api.telegram.org/bot<TOKEN>/getWebhookInfo`
- Check that the Cloud Run service is publicly accessible
- Ensure port 8080 is exposed in Dockerfile
- Review FastAPI logs in Cloud Run

#### Build/Deployment fails

- Check Docker build logs locally first
- Verify all required files are present (`requirements.txt`, `Dockerfile`, `simple_tg.py`)
- Ensure Dockerfile syntax is correct
- Check Google Cloud permissions and quotas

#### Cold Start Issues

- Cloud Run has cold starts; first request may be slower
- Consider keeping the service warm with periodic requests if needed

### Webhook vs Polling

This implementation uses **webhooks** instead of polling:

**Advantages:**

- More efficient (no constant API calls)
- Better for serverless deployment
- Lower latency for message handling
- Scales automatically with Cloud Run

**Requirements:**

- Publicly accessible HTTPS endpoint
- Webhook URL must be set in Telegram

### Cost Considerations

- Cloud Run charges per request and CPU/memory usage
- Free tier available for light usage
- Monitor usage in Google Cloud Console

### Resources

- [Google Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Google Cloud CLI Documentation](https://cloud.google.com/sdk/gcloud)
- [Telegram Bot API - Webhooks](https://core.telegram.org/bots/api#setwebhook)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
