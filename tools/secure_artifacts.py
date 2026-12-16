"""Authenticated encryption for sensitive research artifacts.

Requires the 'cryptography' package and a Fernet key supplied via environment.
Plaintext files are removed only after encrypted copies are safely written.
"""
import os
from pathlib import Path


class EncryptionConfigurationError(RuntimeError):
    pass


def _fernet():
    key = os.getenv("NOKTEBIN_ARTIFACT_ENCRYPTION_KEY", "").strip()
    if not key:
        raise EncryptionConfigurationError(
            "NOKTEBIN_ARTIFACT_ENCRYPTION_KEY is required to encrypt artifacts"
        )
    try:
        from cryptography.fernet import Fernet, InvalidToken  # noqa: F401
        return Fernet(key.encode("ascii"))
    except ImportError:
        raise EncryptionConfigurationError(
            "Install the cryptography package to encrypt artifacts"
        ) from None
    except (ValueError, UnicodeEncodeError):
        raise EncryptionConfigurationError(
            "NOKTEBIN_ARTIFACT_ENCRYPTION_KEY is not a valid Fernet key"
        ) from None


def encrypt_files(paths):
    """Encrypt each file to <name>.enc, then remove plaintext after success."""
    fernet = _fernet()
    encrypted = []
    for raw_path in paths:
        source = Path(raw_path)
        if not source.is_file():
            raise FileNotFoundError(f"Artifact file not found: {source.name}")
        target = source.with_name(source.name + ".enc")
        ciphertext = fernet.encrypt(source.read_bytes())
        temporary = target.with_name(target.name + ".tmp")
        temporary.write_bytes(ciphertext)
        temporary.replace(target)
        encrypted.append(target)
    for raw_path in paths:
        Path(raw_path).unlink()
    return encrypted


def main():
    import sys
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python tools/secure_artifacts.py FILE [FILE ...]")
    for path in encrypt_files(sys.argv[1:]):
        print(f"Encrypted artifact created: {path.name}")


if __name__ == "__main__":
    main()
