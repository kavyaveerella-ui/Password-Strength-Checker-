import unittest
from app import create_app, db
from app.utils.crypto import encrypt_password, decrypt_password
from app.utils.strength import calculate_entropy, check_password_strength
from app.services.pwned import check_pwned_api
from config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'test-secret-key-12345'
    ENCRYPTION_KEY = '9Y60dp_uCMbRuIEZ1sUqcpOjwtsEFktpXj2LdiKCNdE='

class SecurePassTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_encryption_decryption(self):
        """Verify that server-side Fernet encryption and decryption are matching inverses."""
        password = "P@sswordSecure2026!#$"
        ciphertext = encrypt_password(password)
        
        # Verify it is successfully encrypted (not plaintext)
        self.assertNotEqual(password, ciphertext)
        
        # Verify decryption restores the original plaintext
        decrypted = decrypt_password(ciphertext)
        self.assertEqual(password, decrypted)

    def test_strength_heuristics(self):
        """Verify password strength score and suggestions for weak and strong passwords."""
        # Test a weak sequential password
        weak_audit = check_password_strength("12345")
        self.assertLessEqual(weak_audit['score'], 1)
        self.assertTrue(any("Increase password length" in sug for sug in weak_audit['suggestions']))
        
        # Test a strong complex password
        strong_audit = check_password_strength("S3cur3_P@ss_99_Ch@r!")
        self.assertGreaterEqual(strong_audit['score'], 3)
        self.assertTrue(strong_audit['checks']['length'])
        self.assertTrue(strong_audit['checks']['lowercase'])
        self.assertTrue(strong_audit['checks']['uppercase'])
        self.assertTrue(strong_audit['checks']['number'])
        self.assertTrue(strong_audit['checks']['symbol'])

    def test_pwned_check_service(self):
        """Verify k-Anonymity breach detection via HaveIBeenPwned API client."""
        # Check 'password' (known leaked)
        breached_count = check_pwned_api("password")
        self.assertGreater(breached_count, 0)
        
        # Check a highly complex randomly generated string (expecting 0 breaches)
        unbreached_count = check_pwned_api("z9K_w2Q_mL8_xPqYv4T_2026")
        self.assertEqual(unbreached_count, 0)

if __name__ == '__main__':
    unittest.main()
