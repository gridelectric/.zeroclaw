import urllib.request
import urllib.parse
import json
import sys

# Credentials
CLIENT_ID = '6f6b17aa-c25f-46f1-9df0-922f0a0e154a'
TENANT_ID = '09827d46-08d5-4785-8c86-b89c1ce8fcb1'
CLIENT_SECRET = 'YOUR_CLIENT_SECRET'
USER_EMAIL = 'jcampbell@gridelectriccorp.com'

SCOPES = 'https://graph.microsoft.com/.default'

# Acquire token via client credentials flow
def get_token():
    token_url = f'https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token'
    data = {
        'grant_type': 'client_credentials',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'scope': SCOPES
    }
    data_encoded = urllib.parse.urlencode(data).encode('utf-8')
    req = urllib.request.Request(token_url, data=data_encoded, method='POST')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            if 'access_token' in result:
                return result['access_token']
            else:
                print(f'Token error: {result.get("error_description", "Unknown")}')
                sys.exit(1)
    except Exception as e:
        print(f'Token request failed: {e}')
        sys.exit(1)

# Get emails
token = get_token()
headers = {
    'Authorization': f'Bearer {token}',
    'Content-Type': 'application/json'
}

url = f'https://graph.microsoft.com/v1.0/users/{USER_EMAIL}/mailFolders/Inbox/messages?$top=3&$orderby=receivedDateTime desc'
req = urllib.request.Request(url, headers=headers)

try:
    with urllib.request.urlopen(req) as response:
        emails_data = json.loads(response.read().decode())
        emails = emails_data['value']
        print('Last 3 emails in Inbox:')
        for email in emails:
            sender_email = email['from']['emailAddress']['address']
            sender_name = email['from']['emailAddress'].get('name', sender_email)
            subject = email['subject'] or '(no subject)'
            received = email['receivedDateTime'][:19]
            print(f'- From: {sender_name} ({sender_email}) | Subject: {subject} | {received}')
except Exception as e:
    print(f'Graph API error: {e}')
    try:
        # Try to print response if available
        if hasattr(e, 'read'):
            print(e.read().decode())
    except:
        pass
