from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(password: str) -> str:
    hashed_password = generate_password_hash(password)
    return hashed_password

def is_correct(hashed_password: str, password: str) -> bool:
    is_correct = check_password_hash(hashed_password, password)
    return is_correct
