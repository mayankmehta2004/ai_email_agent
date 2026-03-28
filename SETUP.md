# Gmail Login Setup Guide

This app now allows users to login with their Gmail accounts to analyze their emails using AI.

## Prerequisites

1. Python packages:
```bash
pip install streamlit google-auth-oauthlib google-auth-httplib2 google-api-python-client openai
```

2. Groq API Key (for fast email analysis)

## Setup Instructions

### Step 1: Create Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the **Gmail API**:
   - Click "Enable APIs and Services"
   - Search for "Gmail API"
   - Click "Enable"

4. Create OAuth 2.0 Credentials:
   - Go to "Credentials" in left sidebar
   - Click "Create Credentials" → "OAuth 2.0 Client ID"
   - Choose "Web application"
   - Add redirect URI: `http://localhost:8501`
   - Download the JSON file (this is your `client_secrets.json`)

### Step 2: Configure the App

Option A: **Using client_secrets.json (Recommended for local development)**
- Place the downloaded `client_secrets.json` in the same directory as `app.py`

Option B: **Using Streamlit Secrets (For deployment)**
- Create `.streamlit/secrets.toml`:
```toml
GROQ_API_KEY = "your-groq-api-key"

[google_oauth]
type = "web"
client_id = "your-client-id.apps.googleusercontent.com"
client_secret = "your-client-secret"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
redirect_uris = ["http://localhost:8501"]
```

### Step 3: Run the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## Usage

1. Click "📧 Login with Gmail"
2. You'll be redirected to Google's login page
3. Grant permission to access your Gmail (read-only)
4. You'll be redirected back to the app
5. Click "🚀 Analyze My Inbox Now" to analyze your recent emails using AI

## Features

- ✅ User-friendly Gmail OAuth login
- ✅ Read-only access to emails (no data modification)
- ✅ Fast AI analysis using Groq's LPU
- ✅ Automatic token refresh
- ✅ Logout option

## Troubleshooting

**"Could not create OAuth flow"**
- Ensure `client_secrets.json` is in the project directory OR
- Ensure `[google_oauth]` is properly configured in `.streamlit/secrets.toml`

**"Failed to connect to Gmail service"**
- Verify Gmail API is enabled in Google Cloud Console
- Check that credentials are still valid

**Redirect URI mismatch**
- Ensure the redirect URI in Google Console matches your app's deployment URL
- For local: `http://localhost:8501`
