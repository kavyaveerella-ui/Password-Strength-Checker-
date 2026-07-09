from flask import Blueprint, render_template, request, jsonify
from app.utils.strength import check_password_strength
from app.services.pwned import check_pwned_api

bp = Blueprint('password_checker', __name__)

@bp.route('/')
def index():
    """Serves the interactive password checker UI page."""
    return render_template('password_checker/checker.html', title='Strength Checker')

@bp.route('/check', methods=['POST'])
def check_password():
    """API endpoint to check password strength and breach count."""
    data = request.get_json() or {}
    password = data.get('password', '')
    
    # Compute local Shannon entropy and heuristic requirements
    results = check_password_strength(password)
    
    # Check if the password has been leaked previously
    pwned_count = check_pwned_api(password)
    results['pwned_count'] = pwned_count
    
    return jsonify(results)
