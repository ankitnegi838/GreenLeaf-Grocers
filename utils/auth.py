
from werkzeug.security import generate_password_hash, check_password_hash


# Create password hash
def hash_password(password):
    return generate_password_hash(password)


# Check password
def verify_password(password, password_hash):
    return check_password_hash(password_hash, password)
