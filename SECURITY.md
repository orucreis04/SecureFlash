# Security Policy

SecureFlash uses biometric face data, screenshots, local device state, and encryption keys at runtime. These files must never be committed to GitHub.

## Ignored Runtime Data

- `encrypted_faces/`
- `screenshots/`
- `secret.key`
- `log.json`
- `allowed_disks.json`
- `hidden_volumes.json`
- `user_emails.json`
- `.env`
- `build/` and `dist/`

Only empty `.gitkeep` placeholders are tracked for data folders.

## Before Publishing

Run these checks before pushing:

```sh
git status --short
git ls-files | rg 'secret.key|log.json|user_emails.json|allowed_disks.json|hidden_volumes.json|encrypted_faces/.+|screenshots/.+|\\.env'
```

The second command should return no personal/runtime files except `.gitkeep` placeholders.

## Email Credentials

Email credentials must be provided with environment variables. Use `.env.example` as a template and keep the real `.env` file private.
