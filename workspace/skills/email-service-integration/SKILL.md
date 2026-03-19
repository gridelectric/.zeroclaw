# Email Service Integration Skill

## Purpose
Securely connect to and interact with Microsoft Graph API for email access.

## Security Requirements
- Use OAuth2 flow for authentication
- Secure credential storage
- Token refresh handling
- No plaintext credential logging

## Setup Instructions
1. Register the application in Azure AD
2. Configure OAuth2 authentication
3. Set up secure token storage
4. Implement connection management

## Usage
```
Parameters:
- action: read|send|list|search
- folder: inbox|sent|drafts
- query: search terms (optional)
- limit: number of messages (optional)
```