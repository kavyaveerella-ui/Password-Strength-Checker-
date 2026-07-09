from flask import Blueprint, render_template

bp = Blueprint('general', __name__)

@bp.route('/')
def index():
    """Serves the main landing page."""
    return render_template('index.html')
