# Encrypted research artifacts

The manual research workflow encrypts both `output.json` and `brief.json`
with Fernet authenticated encryption before upload. The plaintext files are
deleted after the encrypted copies have been written. Only `.enc` files are
uploaded as the workflow artifact.

## One-time setup

1. Generate a Fernet key in a trusted Python environment with the
   `cryptography` package:

   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

2. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
3. Name it `NOKTEBIN_ARTIFACT_ENCRYPTION_KEY` and paste the generated key as its value.
4. Never commit the key, put it in a workflow input, or paste it into chat.
5. Keep a secure backup of the key. If it is lost, previously encrypted artifacts
   cannot be decrypted.

The same key can decrypt the downloaded `.enc` files with Python:

```python
from cryptography.fernet import Fernet
from pathlib import Path

key = b"YOUR_KEY"
ciphertext = Path("output.json.enc").read_bytes()
Path("output.json").write_bytes(Fernet(key).decrypt(ciphertext))
```

## Credential handling

- LLM and search API credentials are read only from environment variables populated
  from GitHub Actions Secrets; never store them in source files.
- `.env`, local key files, and generated plaintext research files are ignored by Git.
- Provider errors intentionally omit response bodies and authorization headers.
- Workflow summaries contain status metadata, not full scripts or source snippets.

Encryption protects downloaded artifact contents at rest. It does not hide data
from the running workflow, the configured API providers, or anyone who can read
the plaintext while the job is executing. Rotate exposed API keys at their
providers. Repository history must be audited separately if a secret was ever
committed.
