import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from cryptography.fernet import Fernet, InvalidToken
    HAS_CRYPTOGRAPHY = True
except ImportError:
    HAS_CRYPTOGRAPHY = False

from tools.secure_artifacts import (
    EncryptionConfigurationError,
    encrypt_files,
)


@unittest.skipUnless(HAS_CRYPTOGRAPHY, "cryptography package is required")
class SecureArtifactTests(unittest.TestCase):
    def test_encrypts_and_removes_plaintext(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "output.json"
            original = b'{"private":"research"}'
            source.write_bytes(original)
            key = Fernet.generate_key().decode("ascii")
            with patch.dict(os.environ, {"NOKTEBIN_ARTIFACT_ENCRYPTION_KEY": key}):
                result = encrypt_files([source])
            self.assertFalse(source.exists())
            encrypted = result[0]
            self.assertTrue(encrypted.exists())
            self.assertEqual(Fernet(key.encode()).decrypt(encrypted.read_bytes()), original)

    def test_missing_key_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(EncryptionConfigurationError):
                encrypt_files(["not-used.json"])


if __name__ == "__main__":
    unittest.main()
