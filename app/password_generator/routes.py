from flask import Blueprint, render_template, request, jsonify
import secrets
import string

bp = Blueprint('password_generator', __name__)

@bp.route('/')
def index():
    """Serves the interactive password generator UI page."""
    return render_template('password_generator/generator.html', title='Password Generator')

@bp.route('/generate', methods=['POST'])
def generate_password():
    """API endpoint to generate a cryptographically secure random password."""
    data = request.get_json() or {}
    
    try:
        length = int(data.get('length', 16))
    except ValueError:
        length = 16
        
    use_upper = data.get('uppercase', True)
    use_lower = data.get('lowercase', True)
    use_digits = data.get('digits', True)
    use_symbols = data.get('symbols', True)
    
    # Enforce safe length constraints
    if length < 6 or length > 128:
        return jsonify({'error': 'Length must be between 6 and 128 characters.'}), 400
        
    # Build character pool
    chars = ""
    mandatory_pools = []
    
    if use_upper:
        chars += string.ascii_uppercase
        mandatory_pools.append(string.ascii_uppercase)
    if use_lower:
        chars += string.ascii_lowercase
        mandatory_pools.append(string.ascii_lowercase)
    if use_digits:
        chars += string.digits
        mandatory_pools.append(string.digits)
    if use_symbols:
        special_chars = "!@#$%^&*()-_=+[]{}|;:',.<>/?~"
        chars += special_chars
        mandatory_pools.append(special_chars)
        
    if not chars:
        return jsonify({'error': 'At least one character type must be selected.'}), 400
        
    # Generate secure random characters
    # To guarantee at least one char from each requested category:
    password_chars = []
    for pool in mandatory_pools:
        password_chars.append(secrets.choice(pool))
        
    # Fill up the rest of the password length
    remaining_length = length - len(password_chars)
    if remaining_length > 0:
        password_chars.extend(secrets.choice(chars) for _ in range(remaining_length))
        
    # Shuffle to prevent predictable starting characters
    secrets.SystemRandom().shuffle(password_chars)
    password = "".join(password_chars)
    
    return jsonify({'password': password})
