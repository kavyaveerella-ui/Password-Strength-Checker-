import math
import re

def calculate_entropy(password: str) -> float:
    """Calculates the Shannon entropy of a password based on length and character sets used."""
    if not password:
        return 0.0
    
    length = len(password)
    pool_size = 0
    
    if any(c.islower() for c in password):
        pool_size += 26
    if any(c.isupper() for c in password):
        pool_size += 26
    if any(c.isdigit() for c in password):
        pool_size += 10
        
    # Check for symbols/special characters
    special_chars = "!@#$%^&*()-_=+[]{}|;:',.<>/?~`\"\\"
    if any(c in special_chars for c in password) or any(not c.isalnum() for c in password):
        pool_size += 33
        
    if pool_size == 0:
        return 0.0
        
    entropy = length * math.log2(pool_size)
    return round(entropy, 2)

def estimate_crack_time(entropy: float) -> str:
    """Estimates the brute-force crack time assuming a fast GPU cluster (10 billion guesses/sec)."""
    if entropy == 0:
        return "Instant"
        
    guesses = 2 ** entropy
    guesses_per_second = 10_000_000_000 # 10 Billion guesses per second
    
    seconds = guesses / guesses_per_second
    
    if seconds < 1:
        return "Instantaneously"
    
    minutes = seconds / 60
    if minutes < 60:
        return f"{math.ceil(minutes)} minute{'s' if math.ceil(minutes) > 1 else ''}"
        
    hours = minutes / 60
    if hours < 24:
        return f"{math.ceil(hours)} hour{'s' if math.ceil(hours) > 1 else ''}"
        
    days = hours / 24
    if days < 30:
        return f"{math.ceil(days)} day{'s' if math.ceil(days) > 1 else ''}"
        
    months = days / 30
    if months < 12:
        return f"{math.ceil(months)} month{'s' if math.ceil(months) > 1 else ''}"
        
    years = months / 12
    if years < 1000:
        return f"{math.ceil(years)} year{'s' if math.ceil(years) > 1 else ''}"
    elif years < 1_000_000:
        return f"{math.ceil(years/1000)} thousand years"
    elif years < 1_000_000_000:
        return f"{math.ceil(years/1_000_000)} million years"
    else:
        return f"{math.ceil(years/1_000_000_000)} billion years"

def check_password_strength(password: str) -> dict:
    """Performs heuristic security checks and entropy evaluation on a password."""
    if not password:
        return {
            "score": 0,
            "entropy": 0.0,
            "crack_time": "Instant",
            "checks": {
                "length": False,
                "lowercase": False,
                "uppercase": False,
                "number": False,
                "symbol": False
            },
            "suggestions": ["Password cannot be empty."]
        }
        
    length = len(password)
    entropy = calculate_entropy(password)
    
    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    special_chars = "!@#$%^&*()-_=+[]{}|;:',.<>/?~`\"\\"
    has_symbol = any(c in special_chars for c in password) or any(not c.isalnum() for c in password)
    
    suggestions = []
    
    # 1. Length Heuristics
    if length < 8:
        suggestions.append("Increase password length to at least 8 characters (12+ is recommended).")
    elif length < 12:
        suggestions.append("A length of 12 or more characters would make this significantly stronger.")
        
    # 2. Composition Heuristics
    if not has_lower:
        suggestions.append("Add at least one lowercase letter.")
    if not has_upper:
        suggestions.append("Add at least one uppercase letter.")
    if not has_digit:
        suggestions.append("Add at least one number.")
    if not has_symbol:
        suggestions.append("Add at least one special character (e.g., !, @, $, %, &).")
        
    # 3. Simple Pattern / Sequence Checks
    if re.search(r'(.)\1\1', password):
        suggestions.append("Avoid repeating the same character three or more times in a row.")
        
    # Common keyboard/alphabet layouts and word patterns
    lower_pw = password.lower()
    sequences = ["12345", "54321", "qwerty", "asdfgh", "abcdef", "password", "admin123", "securepass"]
    for seq in sequences:
        if seq in lower_pw:
            suggestions.append(f"Avoid embedding common sequences or phrases like '{seq}'.")
            
    # Score calculation (0 to 4 scale)
    # 0: Very Weak, 1: Weak, 2: Fair, 3: Strong, 4: Very Strong
    if entropy < 30:
        score = 0
    elif entropy < 50:
        score = 1
    elif entropy < 65:
        score = 2
    elif entropy < 80:
        score = 3
    else:
        score = 4
        
    # Enforce standard ceilings if length requirements are not met
    if length < 8:
        score = min(score, 1)
    elif length < 10:
        score = min(score, 2)
        
    return {
        "score": score,
        "entropy": entropy,
        "crack_time": estimate_crack_time(entropy),
        "checks": {
            "length": length >= 8,
            "lowercase": has_lower,
            "uppercase": has_upper,
            "number": has_digit,
            "symbol": has_symbol
        },
        "suggestions": suggestions
    }
