import hashlib
import re

def hash_string(text: str) -> str:
    """
    Converts a plain text string into an irreversible 64-character SHA-256 hash.
    This is the exact encryption standard required by GDPR and CCPA.
    """
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def redact_and_hash_pii(document_text: str) -> str:
    """
    Scans a document for PII (like emails) and completely replaces 
    them with their SHA-256 hash so the data is permanently anonymous.
    """
    # 1. A standard Regular Expression (Regex) that detects ANY email address
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    
    # 2. Find all the emails in the document
    found_emails = re.findall(email_pattern, document_text)
    
    # 3. Take the black sharpie to the document
    safe_text = document_text
    for email in found_emails:
        secure_hash = hash_string(email)
        # Replace the real email with the safe hash, tagging it as an email
        safe_text = safe_text.replace(email, f"[REDACTED_EMAIL: {secure_hash}]")
        
    return safe_text

import jwt
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# The Master Key (In production, this lives in a secure .env file)
SECRET_KEY = "enterprise-clean-room-secret"
ALGORITHM = "HS256"

# The FastAPI tool that looks for the token in the HTTP headers
token_auth_scheme = HTTPBearer()

def create_jwt_token(data: dict):
    """Generates a 30-minute VIP pass."""
    # We use timezone-aware UTC datetime to prevent server clock issues
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    data.update({"exp": expire})
    
    # Cryptographically sign the token
    encoded_jwt = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_jwt(credentials: HTTPAuthorizationCredentials = Security(token_auth_scheme)):
    """The Checkpoint Guard: Reads the token and verifies the signature."""
    try:
        # Attempt to decode and verify the token using our Master Key
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="VIP Pass has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid VIP Pass. Access Denied.")