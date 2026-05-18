import os
import pickle
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.errors import HttpError

# ======================== CONFIGURATION ========================
CREDENTIALS_PATH = r"C:\Docs\Cameron_Gmail\credentials.json"
TOKEN_PATH = r"C:\Docs\Cameron_Gmail\token.pickle"
# ============================================================

SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.send'
]

class GmailAgent:
    def __init__(self):
        self.service = None
        self.authenticate()

    def authenticate(self):
        creds = None
        if os.path.exists(TOKEN_PATH):
            with open(TOKEN_PATH, 'rb') as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
                creds = flow.run_local_server(port=0)

            with open(TOKEN_PATH, 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('gmail', 'v1', credentials=creds)
        print("✅ Gmail Agent authenticated successfully!")

    def list_emails(self, max_results=10, query=""):
        try:
            results = self.service.users().messages().list(
                userId='me', maxResults=max_results, q=query
            ).execute()
            return results.get('messages', [])
        except Exception as e:
            print(f"Error listing emails: {e}")
            return []

    def get_email(self, msg_id):
        try:
            return self.service.users().messages().get(
                userId='me', id=msg_id, format='full'
            ).execute()
        except Exception as e:
            print(f"Error getting email: {e}")
            return None

    def send_email(self, to: str, subject: str, body: str):
        try:
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            sent = self.service.users().messages().send(
                userId='me', body={'raw': raw}
            ).execute()
            print(f"✅ Email sent to {to}")
            return sent['id']
        except Exception as e:
            print(f"Error sending email: {e}")
            return None

    def reply_to_email(self, original_msg_id: str, reply_body: str):
        try:
            original = self.service.users().messages().get(
                userId='me', id=original_msg_id, format='metadata'
            ).execute()

            headers = {h['name'].lower(): h['value'] for h in original['payload']['headers']}
            
            msg = MIMEMultipart()
            msg['to'] = headers.get('from')
            msg['subject'] = "Re: " + headers.get('subject', '').replace("Re: ", "")
            msg['In-Reply-To'] = headers.get('message-id', '')
            msg['References'] = headers.get('references', headers.get('message-id', ''))
            
            msg.attach(MIMEText(reply_body, 'plain'))

            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            
            reply = self.service.users().messages().send(
                userId='me', 
                body={'raw': raw, 'threadId': original.get('threadId')}
            ).execute()

            print(f"✅ Replied successfully")
            return reply['id']
        except Exception as e:
            print(f"Error replying: {e}")
            return None

    def delete_email(self, msg_id: str, permanent: bool = False):
        try:
            if permanent:
                self.service.users().messages().delete(userId='me', id=msg_id).execute()
                print(f"🗑️ Permanently deleted")
            else:
                self.service.users().messages().trash(userId='me', id=msg_id).execute()
                print(f"🗑️ Moved to trash")
            return True
        except Exception as e:
            print(f"Error deleting: {e}")
            return False

    def detect_signals(self, max_results=10):
        """
        Scans recent emails for high-signal content.
        Returns a list of signal dictionaries.
        """
        print("🔍 Detecting signals in Gmail...")
        messages = self.list_emails(max_results=max_results)
        signals = []

        # High-signal keywords
        HIGH_SIGNAL_KEYWORDS = [
            "urgent", "action required", "github", "launch", "critical", 
            "deployment", "school", "bella", "odin", "stephane"
        ]
        
        # High-signal senders
        HIGH_SIGNAL_SENDERS = [
            "dubestephane@proton.me",
            "noreply@github.com",
            "alerts@google.com"
        ]

        for msg_info in messages:
            msg = self.get_email(msg_info['id'])
            if not msg:
                continue

            headers = {h['name'].lower(): h['value'] for h in msg['payload']['headers']}
            subject = headers.get('subject', '').lower()
            sender = headers.get('from', '').lower()
            snippet = msg.get('snippet', '').lower()
            
            is_signal = False
            matched_keywords = []

            # Check senders
            if any(hs_sender in sender for hs_sender in HIGH_SIGNAL_SENDERS):
                is_signal = True
                matched_keywords.append("high-priority-sender")

            # Check keywords
            for kw in HIGH_SIGNAL_KEYWORDS:
                if kw in subject or kw in snippet:
                    is_signal = True
                    matched_keywords.append(kw)

            if is_signal:
                signals.append({
                    "id": msg_info['id'],
                    "subject": headers.get('subject', 'No Subject'),
                    "sender": headers.get('from', 'Unknown Sender'),
                    "snippet": msg.get('snippet', ''),
                    "keywords": list(set(matched_keywords))
                })

        return signals


# ========================
if __name__ == "__main__":
    agent = GmailAgent()
    print("\n📧 Testing Gmail Agent...")
    emails = agent.list_emails(max_results=5)
    print(f"Found {len(emails)} emails.")
    