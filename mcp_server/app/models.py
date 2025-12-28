from typing import Optional, Dict, Any
from bson import ObjectId

def validate_user_data(name: str, email: str, age: Optional[int] = None) -> Dict[str, Any]:
    """Simple validation for user data"""
    if not name or not isinstance(name, str):
        raise ValueError("Name must be a non-empty string")
    if not email or not isinstance(email, str) or "@" not in email:
        raise ValueError("Email must be a valid email address")
    if age is not None and (not isinstance(age, int) or age < 0):
        raise ValueError("Age must be a positive integer")
    
    return {"name": name.strip(), "email": email.strip(), "age": age}