document.addEventListener('DOMContentLoaded', () => {
    // 1. Flash message alert close trigger
    const alertCloses = document.querySelectorAll('.alert-close');
    alertCloses.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const alertBox = e.target.closest('.alert');
            if (alertBox) alertBox.remove();
        });
    });

    // 2. Local Password field eye-toggle helper
    const togglePasswordButtons = document.querySelectorAll('.toggle-password-btn');
    togglePasswordButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-target');
            const targetInput = document.getElementById(targetId);
            const iconSpan = btn.querySelector('span');
            
            if (targetInput.type === 'password') {
                targetInput.type = 'text';
                iconSpan.textContent = '🔒'; // Toggle indicator
            } else {
                targetInput.type = 'password';
                iconSpan.textContent = '👁️';
            }
        });
    });
});

// Modal Dialog Utilities
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
    }
}

// Clipboard copying utility with tooltip support
function copyToClipboard(text, tooltipId, successMsg = "Copied!") {
    if (!text) return;
    navigator.clipboard.writeText(text).then(() => {
        const tooltip = document.getElementById(tooltipId);
        if (tooltip) {
            tooltip.textContent = successMsg;
            tooltip.classList.add('show');
            setTimeout(() => {
                tooltip.classList.remove('show');
            }, 1800);
        }
    }).catch(err => {
        console.error('Error copying text to clipboard:', err);
    });
}

// Asynchronously reveal encrypted password for a saved credential card
async function revealStoredPassword(credId, inputId, btn) {
    const passwordInput = document.getElementById(inputId);
    if (!passwordInput) return;
    
    const iconSpan = btn.querySelector('span');
    
    // Toggle visibility if already fetched and visible
    if (passwordInput.type === 'text') {
        passwordInput.type = 'password';
        iconSpan.textContent = '👁️';
        return;
    }
    
    // Toggle visibility if already decrypted previously (not placeholder)
    if (passwordInput.value && passwordInput.value !== '********') {
        passwordInput.type = 'text';
        iconSpan.textContent = '🔒';
        return;
    }
    
    // Perform secure AJAX decryption request
    try {
        btn.disabled = true;
        const response = await fetch(`/dashboard/credentials/${credId}/reveal`);
        const result = await response.json();
        
        if (response.ok && result.password) {
            passwordInput.value = result.password;
            passwordInput.type = 'text';
            iconSpan.textContent = '🔒';
        } else {
            alert(result.error || 'Failed to decrypt credential.');
        }
    } catch (err) {
        console.error('API connection issue:', err);
        alert('Could not reach backend decryptor service.');
    } finally {
        btn.disabled = false;
    }
}
