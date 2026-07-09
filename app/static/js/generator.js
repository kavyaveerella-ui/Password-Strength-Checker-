document.addEventListener('DOMContentLoaded', () => {
    // Select elements
    const passwordDisplay = document.getElementById('password-display');
    const lengthSlider = document.getElementById('length-slider');
    const lengthVal = document.getElementById('length-val');
    const modeRandom = document.getElementById('mode-random');
    const modePassphrase = document.getElementById('mode-passphrase');
    const charOptionsContainer = document.getElementById('char-options-container');
    const passphraseOptionsContainer = document.getElementById('passphrase-options-container');
    
    // Checkboxes
    const optUppercase = document.getElementById('opt-uppercase');
    const optLowercase = document.getElementById('opt-lowercase');
    const optNumbers = document.getElementById('opt-numbers');
    const optSymbols = document.getElementById('opt-symbols');
    const optCapitalize = document.getElementById('opt-capitalize');
    const optAddNumber = document.getElementById('opt-add-number');
    
    // Buttons
    const copyBtn = document.getElementById('copy-btn');
    const regenerateBtn = document.getElementById('regenerate-btn');
    
    // Strength display elements
    const genStrengthLabel = document.getElementById('gen-strength-label');
    const genStrengthPercentage = document.getElementById('gen-strength-percentage');
    const genStrengthBar = document.getElementById('gen-strength-bar');
    const genEntropy = document.getElementById('gen-entropy');
    const genCrackTime = document.getElementById('gen-crack-time');

    // 100 friendly words for Passphrase Mode
    const wordList = [
        "correct", "horse", "battery", "staple", "apple", "banana", "cherry", "dragon", 
        "eagle", "forest", "guitar", "harbor", "island", "jungle", "kitten", "lemon", 
        "monkey", "needle", "ocean", "pencil", "queen", "rabbit", "shadow", "tiger", 
        "umbrella", "valley", "window", "yellow", "zebra", "anchor", "bottle", "candle", 
        "desert", "engine", "flower", "garden", "hammer", "jacket", "lantern", "magnet", 
        "nephew", "orange", "planet", "rocket", "sailor", "tunnel", "violin", "wizard", 
        "active", "bright", "clever", "danger", "energy", "flight", "glory", "honest", 
        "impact", "legend", "motion", "nature", "oxygen", "parade", "rhythm", "silent", 
        "theory", "unique", "victory", "winter", "wonder", "beacon", "cipher", "matrix", 
        "vertex", "vector", "binary", "system", "kernel", "daemon", "server", "router", 
        "client", "packet", "signal", "uplink", "bypass", "portal", "vortex", "cobalt", 
        "silver", "bronze", "copper", "carbon", "helium", "quartz", "granite", "marble", 
        "timber", "canyon", "glacier", "geyser", "summit", "meadow", "tundra", "savanna"
    ];

    // Initialize UI and run generator
    initMode();
    generate();

    // Event Listeners
    modeRandom.addEventListener('change', initMode);
    modePassphrase.addEventListener('change', initMode);
    lengthSlider.addEventListener('input', () => {
        lengthVal.textContent = lengthSlider.value;
        generate();
    });
    
    [optUppercase, optLowercase, optNumbers, optSymbols, optCapitalize, optAddNumber].forEach(checkbox => {
        checkbox.addEventListener('change', generate);
    });

    regenerateBtn.addEventListener('click', generate);
    copyBtn.addEventListener('click', () => {
        copyToClipboard(passwordDisplay.textContent, 'copy-tooltip');
    });

    function initMode() {
        if (modeRandom.checked) {
            // Setup slider for Random Characters mode
            lengthSlider.min = 8;
            lengthSlider.max = 64;
            if (parseInt(lengthSlider.value) < 8) lengthSlider.value = 16;
            lengthVal.textContent = lengthSlider.value;
            
            charOptionsContainer.style.display = 'block';
            passphraseOptionsContainer.style.display = 'none';
        } else {
            // Setup slider for Passphrase word counts
            lengthSlider.min = 3;
            lengthSlider.max = 10;
            if (parseInt(lengthSlider.value) > 10) lengthSlider.value = 4;
            lengthVal.textContent = lengthSlider.value;
            
            charOptionsContainer.style.display = 'none';
            passphraseOptionsContainer.style.display = 'block';
        }
        generate();
    }

    function generate() {
        if (modeRandom.checked) {
            generateRandomCharacters();
        } else {
            generatePassphrase();
        }
    }

    // Cryptographically secure index selection
    function getSecureRandomInt(max) {
        const array = new Uint32Array(1);
        window.crypto.getRandomValues(array);
        return array[0] % max;
    }

    function generateRandomCharacters() {
        const length = parseInt(lengthSlider.value);
        let charPool = "";
        const mandatoryChars = [];

        if (optUppercase.checked) {
            const upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
            charPool += upper;
            mandatoryChars.push(upper[getSecureRandomInt(upper.length)]);
        }
        if (optLowercase.checked) {
            const lower = "abcdefghijklmnopqrstuvwxyz";
            charPool += lower;
            mandatoryChars.push(lower[getSecureRandomInt(lower.length)]);
        }
        if (optNumbers.checked) {
            const numbers = "0123456789";
            charPool += numbers;
            mandatoryChars.push(numbers[getSecureRandomInt(numbers.length)]);
        }
        if (optSymbols.checked) {
            const symbols = "!@#$%^&*()-_=+[]{}|;:',.<>/?~";
            charPool += symbols;
            mandatoryChars.push(symbols[getSecureRandomInt(symbols.length)]);
        }

        if (charPool === "") {
            passwordDisplay.textContent = "Select at least 1 option";
            passwordDisplay.style.color = "var(--accent-red)";
            resetMetrics();
            return;
        }
        
        passwordDisplay.style.color = "";

        // Fill remaining length
        let password = [...mandatoryChars];
        const fillLength = length - password.length;
        for (let i = 0; i < fillLength; i++) {
            password.push(charPool[getSecureRandomInt(charPool.length)]);
        }

        // Shuffle generated characters
        for (let i = password.length - 1; i > 0; i--) {
            const j = getSecureRandomInt(i + 1);
            [password[i], password[j]] = [password[j], password[i]];
        }

        const generated = password.join('');
        passwordDisplay.textContent = generated;
        auditGeneratedStrength(generated);
    }

    function generatePassphrase() {
        const wordCount = parseInt(lengthSlider.value);
        const capitalize = optCapitalize.checked;
        const addNumber = optAddNumber.checked;
        
        const selectedWords = [];
        for (let i = 0; i < wordCount; i++) {
            let word = wordList[getSecureRandomInt(wordList.length)];
            if (capitalize) {
                word = word.charAt(0).toUpperCase() + word.slice(1);
            }
            selectedWords.push(word);
        }

        let generated = selectedWords.join('-');
        
        if (addNumber) {
            const randomNum = getSecureRandomInt(100); // 0-99
            generated += `-${randomNum}`;
        }

        passwordDisplay.textContent = generated;
        passwordDisplay.style.color = "";
        auditGeneratedStrength(generated);
    }

    function resetMetrics() {
        genStrengthBar.className = "strength-meter-fill";
        genStrengthLabel.textContent = "Weak";
        genStrengthLabel.className = "strength-text";
        genStrengthPercentage.textContent = "0%";
        genEntropy.textContent = "0.00 bits";
        genCrackTime.textContent = "Instant";
    }

    function auditGeneratedStrength(password) {
        // Entropy calculation
        const len = password.length;
        let poolSize = 0;
        
        if (/[a-z]/.test(password)) poolSize += 26;
        if (/[A-Z]/.test(password)) poolSize += 26;
        if (/[0-9]/.test(password)) poolSize += 10;
        if (/[^a-zA-Z0-9]/.test(password)) poolSize += 33;
        
        if (poolSize === 0) {
            resetMetrics();
            return;
        }

        const entropy = len * Math.log2(poolSize);
        genEntropy.textContent = `${entropy.toFixed(2)} bits`;

        // Estimate Crack Time
        const guesses = Math.pow(2, entropy);
        const guessesPerSecond = 10000000000; // 10 billion
        const seconds = guesses / guessesPerSecond;
        genCrackTime.textContent = formatTime(seconds);

        // Strength Score (0 to 4)
        let score = 0;
        if (entropy < 30) score = 0;
        else if (entropy < 50) score = 1;
        else if (entropy < 65) score = 2;
        else if (entropy < 80) score = 3;
        else score = 4;

        if (len < 8) score = Math.min(score, 1);
        else if (len < 10) score = Math.min(score, 2);

        // Update UI
        const labels = ['Very Weak', 'Weak', 'Fair', 'Strong', 'Very Strong'];
        const percentages = ['5%', '25%', '50%', '75%', '100%'];

        genStrengthBar.className = `strength-meter-fill strength-score-${score}`;
        genStrengthLabel.textContent = labels[score];
        genStrengthLabel.className = `strength-text strength-text-${score}`;
        genStrengthPercentage.textContent = percentages[score];
        genStrengthPercentage.className = `strength-text strength-text-${score}`;
    }

    function formatTime(seconds) {
        if (seconds < 1) return "Instantaneously";
        const minutes = seconds / 60;
        if (minutes < 60) return `${Math.ceil(minutes)} minutes`;
        const hours = minutes / 60;
        if (hours < 24) return `${Math.ceil(hours)} hours`;
        const days = hours / 24;
        if (days < 30) return `${Math.ceil(days)} days`;
        const months = days / 30;
        if (months < 12) return `${Math.ceil(months)} months`;
        const years = months / 12;
        if (years < 1000) return `${Math.ceil(years)} years`;
        if (years < 1000000) return `${Math.ceil(years / 1000)}k years`;
        if (years < 1000000000) return `${Math.ceil(years / 1000000)} million years`;
        return `${Math.ceil(years / 1000000000)} billion years`;
    }
});
