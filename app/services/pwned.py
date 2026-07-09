import hashlib
import requests

def check_pwned_api(password: str) -> int:
    """Checks if a password has been leaked in a known breach.
    
    Uses HaveIBeenPwned API with k-Anonymity. Only the SHA-1 prefix (5 hex chars)
    is sent to the API. Matching is performed locally on the returned list.
    
    Returns:
        int: The number of times the password has appeared in breaches, or 0 if safe/not found.
    """
    if not password:
        return 0
        
    # Compute SHA-1 hash and convert to uppercase hex
    sha1_hash = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
    prefix = sha1_hash[:5]
    suffix = sha1_hash[5:]
    
    url = f"https://api.pwnedpasswords.com/range/{prefix}"
    
    try:
        # Request list of matching hashes with standard timeout
        response = requests.get(url, headers={'User-Agent': 'SecurePass-App'}, timeout=5)
        if response.status_code != 200:
            return 0
            
        # Search the returned list of suffix:count lines
        for line in response.text.splitlines():
            if ':' in line:
                ret_suffix, count_str = line.split(':')
                if ret_suffix == suffix:
                    return int(count_str)
        return 0
    except requests.RequestException:
        # In case of API failure, network down, etc., fail gracefully by returning 0
        return 0
