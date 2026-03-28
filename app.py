import streamlit as st
import json
import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from openai import OpenAI

# --- 1. SETUP & KEYS ---
GROQ_API_KEY = st.secrets["GROQ_API_KEY"]

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY
)

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
CLIENT_SECRETS_FILE = 'client_secrets.json'
REDIRECT_URI = 'http://localhost:8501'

# --- 2. GMAIL OAUTH LOGIC ---
def load_credentials_from_json():
    """Try to load pre-saved credentials from client_secrets.json"""
    try:
        if os.path.exists(CLIENT_SECRETS_FILE):
            return json.load(open(CLIENT_SECRETS_FILE))
    except:
        pass
    return None

def get_oauth_flow():
    """Create OAuth flow for Gmail login"""
    secrets = load_credentials_from_json()
    if not secrets and "google_oauth" in st.secrets:
        secrets = st.secrets["google_oauth"]

    if not secrets:
        st.error("Google OAuth credentials not configured. Please add client_secrets.json or configure st.secrets['google_oauth']")
        return None

    flow = Flow.from_client_config(
        secrets,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )
    return flow

def get_gmail_service():
    """Build Gmail service using OAuth token from session state."""
    if 'credentials' not in st.session_state or not st.session_state.credentials:
        return None

    creds = st.session_state.credentials

    # Refresh the token if it has expired
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            st.session_state.credentials = creds

    return build('gmail', 'v1', credentials=creds)

# --- 3. GROQ AI LOGIC ---
def analyze_with_groq(subject, snippet):
    # Using Llama 3 on Groq for insane speed
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a fast-speed email assistant. Summarize into one short sentence and pick a category: [Urgent, Work, Personal, or Spam]."},
            {"role": "user", "content": f"Subject: {subject}\nSnippet: {snippet}"}
        ]
    )
    return response.choices[0].message.content

# --- 4. THE WEB INTERFACE (UI) ---
st.set_page_config(page_title="Lightning AI Email", page_icon="⚡")
st.title("⚡ Lightning Fast AI Email Agent")
st.write("Using Groq LPU technology to triage your inbox instantly.")

# Initialize session state
if 'credentials' not in st.session_state:
    st.session_state.credentials = None
if 'user_email' not in st.session_state:
    st.session_state.user_email = None

# Check for authorization code in URL
query_params = st.query_params
if 'code' in query_params and not st.session_state.credentials:
    auth_code = query_params['code']
    try:
        flow = get_oauth_flow()
        if flow:
            creds = flow.fetch_token(code=auth_code)
            st.session_state.credentials = flow.credentials
            st.session_state.user_email = flow.credentials.id_token.get('email', 'User') if hasattr(flow.credentials, 'id_token') else 'User'
            st.success("✅ Successfully logged in!")
            st.rerun()
    except Exception as e:
        st.error(f"Error during login: {e}")

# LOGIN/LOGOUT UI
col1, col2 = st.columns([3, 1])

if st.session_state.credentials:
    with col1:
        st.info(f"✅ Logged in")
    with col2:
        if st.button("🚪 Logout"):
            st.session_state.credentials = None
            st.session_state.user_email = None
            st.rerun()
else:
    with col1:
        st.warning("🔓 Not logged in")
    with col2:
        if st.button("📧 Login with Gmail"):
            flow = get_oauth_flow()
            if flow:
                auth_url, state = flow.authorization_url(prompt='consent')
                st.markdown(f"[Click here to login with Gmail]({auth_url})")
            else:
                st.error("Could not create OAuth flow")

st.divider()

# ANALYZE INBOX SECTION
if st.session_state.credentials:
    if st.button("🚀 Analyze My Inbox Now"):
        try:
            with st.status("Connecting to Gmail...", expanded=True) as status:
                service = get_gmail_service()
                if not service:
                    st.error("Failed to connect to Gmail service")
                else:
                    results = service.users().messages().list(userId='me', maxResults=5).execute()
                    messages = results.get('messages', [])

                    if not messages:
                        st.write("No emails found.")
                        status.update(label="Complete!", state="complete")
                    else:
                        st.write(f"Found {len(messages)} emails. Analyzing...")

                        for msg in messages:
                            full_msg = service.users().messages().get(userId='me', id=msg['id']).execute()
                            headers = full_msg['payload']['headers']
                            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), "No Subject")
                            snippet = full_msg.get('snippet', '')

                            # Run Groq Analysis
                            analysis = analyze_with_groq(subject, snippet)

                            # Show in UI
                            with st.expander(f"✉️ {subject}"):
                                st.markdown(f"**AI Summary:** {analysis}")
                                st.caption(f"Preview: {snippet}")

                        status.update(label="Analysis Finished!", state="complete")

        except Exception as e:
            st.error(f"Something went wrong: {e}")
else:
    st.info("👆 Please login with your Gmail account above to analyze your emails.")