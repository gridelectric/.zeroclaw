import requests
import json

creds_path = 'creds_fixed.json'
with open(creds_path, 'r') as f:
    creds = json.load(f)

tenant_id = creds['tenant_id']
client_id = creds['client_id']
client_secret = creds['client_secret']

url = f'https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token'
data = {
    'grant_type': 'client_credentials',
    'client_id': client_id,
    'client_secret': client_secret,
    'scope': 'https://graph.microsoft.com/.default'
}

response = requests.post(url, data=data)
token_data = response.json()

print(json.dumps(token_data, indent=2))

with open('ms_graph_token.json', 'w') as f:
    json.dump(token_data, f)

print('Token saved to ms_graph_token.json')