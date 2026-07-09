document.addEventListener('DOMContentLoaded', () => {
    const passwordInput = document.getElementById('password-input');
    const strengthBar = document.getElementById('strength-bar');
    const strengthLabel = document.getElementById('strength-label');
    const strengthPercentage = document.getElementById('strength-percentage');
    const entropyValue = document.getElementById('entropy-value');
    const crackTimeValue = document.getElementById('crack-time-value');
    const suggestionBox = document.getElementById('suggestion-box');
    const suggestionList = document.getElementById('suggestion-list');
    const pwnedStatusContainer = document.getElementById('pwned-status-container');
    
    // Checklist criteria selectors
    const critLength = document.getElementById('crit-length');
    const critLower = document.getElementById('crit-lower');
    const critUpper = document.getElementById('crit-upper');
    const critNumber = document.getElementById('crit-number');
    const critSymbol = document.getElementById('crit-symbol');

    let debounceTimer;

    passwordInput.addEventListener('input', () => {
        const password = passwordInput.value;
        
        // 1. Instant client-side criteria feedback
        updateChecklist(password);
        
        // 2. Debounce backend checks to save resources
        clearTimeout(debounceTimer);
        if (!password) {
            resetUI();
            return;
        }
        
        debounceTimer = setTimeout(() => {
            fetchBackendAnalysis(password);
        }, 350); // 350ms delay
    });

    function updateChecklist(password) {
        // Length check
        toggleCritClass(critLength, password.length >= 8);
        // Lowercase check
        toggleCritClass(critLower, /[a-z]/.test(password));
        // Uppercase check
        toggleCritClass(critUpper, /[A-Z]/.test(password));
        // Digit check
        toggleCritClass(critNumber, /[0-9]/.test(password));
        // Special symbol check
        const specialChars = "!@#$%^&*()-_=+[]{}|;:',.<>/?~`\"\\";
        const hasSymbol = [...password].some(c => specialChars.includes(c));
        toggleCritClass(critSymbol, hasSymbol);
    }

    function toggleCritClass(element, isValid) {
        if (isValid) {
            element.classList.add('valid');
        } else {
            element.classList.remove('valid');
        }
    }

    function resetUI() {
        strengthBar.className = 'strength-meter-fill';
        strengthLabel.textContent = 'Enter a password';
        strengthLabel.className = 'strength-text';
        strengthLabel.style.color = 'var(--text-muted)';
        strengthPercentage.textContent = '0%';
        strengthPercentage.style.color = 'var(--text-muted)';
        entropyValue.innerHTML = '0.00 <span style="font-size: 1rem; font-weight: normal; color: var(--text-muted);">bits</span>';
        crackTimeValue.textContent = 'Instant';
        pwnedStatusContainer.innerHTML = '';
        suggestionBox.style.display = 'none';
        
        // Clear checklist
        [critLength, critLower, critUpper, critNumber, critSymbol].forEach(el => el.classList.remove('valid'));
    }

    async function fetchBackendAnalysis(password) {
        try {
            const response = await fetch('/checker/check', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ password })
            });
            const data = await response.json();
            
            if (response.ok) {
                updateUI(data);
            }
        } catch (err) {
            console.error('Failed to query backend password auditor:', err);
        }
    }

    function updateUI(data) {
        // 1. Color and label strength meter
        const score = data.score;
        const labels = ['Very Weak', 'Weak', 'Fair', 'Strong', 'Very Strong'];
        const percentages = ['5%', '25%', '50%', '75%', '100%'];
        
        strengthBar.className = `strength-meter-fill strength-score-${score}`;
        strengthLabel.textContent = labels[score];
        strengthLabel.className = `strength-text strength-text-${score}`;
        strengthLabel.style.color = ''; // reset to class styling
        strengthPercentage.textContent = percentages[score];
        strengthPercentage.className = `strength-text strength-text-${score}`;
        strengthPercentage.style.color = '';
        
        // 2. Pop metrics
        entropyValue.innerHTML = `${data.entropy.toFixed(2)} <span style="font-size: 1rem; font-weight: normal; color: var(--text-muted);">bits</span>`;
        crackTimeValue.textContent = data.crack_time;
        
        // 3. Render HaveIBeenPwned alert
        if (data.pwned_count > 0) {
            pwnedStatusContainer.innerHTML = `
                <div class="breach-alert">
                    <span style="font-size: 1.3rem; margin-top: 0.1rem;">🚨</span>
                    <div>
                        <strong style="display: block; margin-bottom: 0.25rem;">Compromised Password Detected</strong>
                        This password was found in public data breaches <strong>${data.pwned_count.toLocaleString()} times</strong>. Do not use this password!
                    </div>
                </div>
            `;
        } else {
            pwnedStatusContainer.innerHTML = `
                <div class="breach-alert-safe">
                    <span style="font-size: 1.3rem; margin-top: 0.1rem;">🛡️</span>
                    <div>
                        <strong style="display: block; margin-bottom: 0.25rem;">No Compromises Detected</strong>
                        This password was not found in any recorded public data leaks.
                    </div>
                </div>
            `;
        }
        
        // 4. Populate suggestions
        if (data.suggestions && data.suggestions.length > 0) {
            suggestionList.innerHTML = '';
            data.suggestions.forEach(sug => {
                const li = document.createElement('li');
                li.textContent = sug;
                suggestionList.appendChild(li);
            });
            suggestionBox.style.display = 'block';
        } else {
            suggestionBox.style.display = 'none';
        }
    }
});
