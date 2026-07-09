from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import login_required, current_user
from app import db
from app.models import SavedCredential
from app.forms import SavedCredentialForm
from app.utils.crypto import encrypt_password, decrypt_password
from app.utils.strength import check_password_strength
from app.services.pwned import check_pwned_api

bp = Blueprint('dashboard', __name__)

@bp.route('/')
@login_required
def index():
    """Serves the secure password vault dashboard."""
    # Retrieve all credentials owned by the logged-in user, sorted alphabetically
    credentials = current_user.credentials.order_by(SavedCredential.title.asc()).all()
    form = SavedCredentialForm()
    
    # Calculate credential statistics for dashboard widgets
    total = len(credentials)
    weak = 0
    fair = 0
    strong = 0
    very_strong = 0
    compromised = 0
    
    for cred in credentials:
        if cred.strength_score <= 1:
            weak += 1
        elif cred.strength_score == 2:
            fair += 1
        elif cred.strength_score == 3:
            strong += 1
        else:
            very_strong += 1
            
        if cred.is_compromised:
            compromised += 1
            
    stats = {
        'total': total,
        'weak': weak,
        'fair': fair,
        'strong': strong,
        'very_strong': very_strong,
        'compromised': compromised
    }
    
    return render_template(
        'dashboard/index.html',
        title='Vault Dashboard',
        credentials=credentials,
        stats=stats,
        form=form
    )

@bp.route('/credentials', methods=['POST'])
@login_required
def add_credential():
    """Adds a new credential to the user's secure vault."""
    form = SavedCredentialForm()
    if form.validate_on_submit():
        raw_password = form.password.data
        
        # Calculate password metrics on the fly before saving
        strength_info = check_password_strength(raw_password)
        pwned_count = check_pwned_api(raw_password)
        
        # Securely encrypt password text on the server
        encrypted = encrypt_password(raw_password)
        
        cred = SavedCredential(
            user_id=current_user.id,
            title=form.title.data.strip(),
            url=form.url.data.strip() if form.url.data else None,
            username=form.username.data.strip(),
            encrypted_password=encrypted,
            strength_score=strength_info['score'],
            is_compromised=pwned_count > 0
        )
        
        db.session.add(cred)
        db.session.commit()
        flash('Credential saved to vault successfully.', 'success')
    else:
        # Process and flash errors
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Failed to save: {error}", 'danger')
                
    return redirect(url_for('dashboard.index'))

@bp.route('/credentials/<int:cred_id>/edit', methods=['POST'])
@login_required
def edit_credential(cred_id):
    """Edits an existing credential after verifying user ownership."""
    cred = db.session.get(SavedCredential, cred_id)
    if not cred or cred.user_id != current_user.id:
        abort(403)  # Forbidden
        
    form = SavedCredentialForm()
    if form.validate_on_submit():
        raw_password = form.password.data
        
        # Recalculate metrics for edited password
        strength_info = check_password_strength(raw_password)
        pwned_count = check_pwned_api(raw_password)
        
        # Apply changes and encrypt updated password
        cred.title = form.title.data.strip()
        cred.url = form.url.data.strip() if form.url.data else None
        cred.username = form.username.data.strip()
        cred.encrypted_password = encrypt_password(raw_password)
        cred.strength_score = strength_info['score']
        cred.is_compromised = pwned_count > 0
        
        db.session.commit()
        flash('Credential updated successfully.', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Failed to update: {error}", 'danger')
                
    return redirect(url_for('dashboard.index'))

@bp.route('/credentials/<int:cred_id>/delete', methods=['POST'])
@login_required
def delete_credential(cred_id):
    """Deletes a credential from the vault, ensuring ownership."""
    cred = db.session.get(SavedCredential, cred_id)
    if not cred or cred.user_id != current_user.id:
        abort(403)
        
    db.session.delete(cred)
    db.session.commit()
    flash('Credential deleted from vault.', 'info')
    return redirect(url_for('dashboard.index'))

@bp.route('/credentials/<int:cred_id>/reveal', methods=['GET'])
@login_required
def reveal_password(cred_id):
    """Decrypts and reveals a stored password for the authorized owner."""
    cred = db.session.get(SavedCredential, cred_id)
    if not cred or cred.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized.'}), 403
        
    try:
        decrypted_pwd = decrypt_password(cred.encrypted_password)
        return jsonify({'password': decrypted_pwd})
    except Exception:
        return jsonify({'error': 'Decryption failure.'}), 500
