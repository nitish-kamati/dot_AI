"""
Security Helper
Responsibility: Hashing passwords and validating logins using the bcrypt library.
"""
import bcrypt
import logging

logger = logging.getLogger(__name__)

class SecurityHelper:
    """Utility class for cryptographic password transformations."""

    @staticmethod
    def hash_password(password_raw: str) -> str:
        """Generates a secure hash from a plain-text password string."""
        logger.info("Hashing password credentials...")
        # Encode password
        passwd_bytes = password_raw.encode('utf-8')
        # Generate salt and hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(passwd_bytes, salt)
        return hashed.decode('utf-8')

    @staticmethod
    def verify_password(password_raw: str, password_hash: str) -> bool:
        """Verifies if the provided plain-text password matches the stored hash."""
        logger.info("Verifying password credentials...")
        try:
            passwd_bytes = password_raw.encode('utf-8')
            hash_bytes = password_hash.encode('utf-8')
            return bcrypt.checkpw(passwd_bytes, hash_bytes)
        except Exception as e:
            logger.error(f"Error checking password credentials hash: {e}")
            return False
