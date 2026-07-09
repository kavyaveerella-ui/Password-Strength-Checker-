# SecurePass

SecurePass is a Flask-based password management and utility web application featuring a real-time password strength checker, an advanced passphrase and random key generator, and a secure password vault with server-side encryption.

## Features

- **Interactive Password Strength Checker:** Computes Shannon entropy, estimates offline brute-force crack times, and displays real-time structural audits.
- **Leaked Password Detection:** Integrates HaveIBeenPwned's API using **k-Anonymity** (only the first 5 characters of the SHA-1 hash are shared, keeping queries anonymous).
- **Advanced Key Generator:** Supports client-side cryptographic random keys and human-readable word-based passphrases (correct-horse-battery-staple).
- **Secure Password Vault:** Saves credentials to a local database. Passwords are encrypted on the server before storage using **AES-128 Fernet encryption**.
- **Modern UI:** Sleek, glassmorphic dark-theme design built with Vanilla CSS and responsive components.

---

## Installation & Setup

### 1. Prerequisites
- Python 3.8+ installed.

### 2. Configure Virtual Environment & Dependencies
Create a virtual environment and install the required modules:

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install requirements
pip install -r SecurePass/requirements.txt
```

### 3. Environment Configuration
Create a `.env` file inside the `SecurePass/` folder with the following variables:

```env
FLASK_APP=run.py
FLASK_DEBUG=1
SECRET_KEY=your_flask_session_secret_key
ENCRYPTION_KEY=your_base64_fernet_encryption_key
DATABASE_URL=sqlite:///securepass.db
```

*Note: You can generate a valid Fernet key in Python via `base64.urlsafe_b64encode(os.urandom(32))`.*

---

## Running the Application

To run the Flask application server:

```bash
cd SecurePass
python run.py
```

Open your browser and navigate to `http://127.0.0.1:5000`.

---

## Running Tests

To execute the unit test suite:

```bash
cd SecurePass
python -m unittest test_app.py
```
