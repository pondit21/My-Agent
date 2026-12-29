from pwdlib import PasswordHash

# Use Argon2 (recommended modern password hashing algorithm)
_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a plain-text password using Argon2."""
    return _password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against a stored Argon2 hash."""
    return _password_hash.verify(plain_password, hashed_password)
