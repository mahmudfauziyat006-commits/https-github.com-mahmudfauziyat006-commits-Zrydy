# Zrydy

Zrydy is a Flask-based social application with account registration and login, profiles, a post feed, likes, comments, follows, blocks, direct messages, group conversations, notifications, and a local camera preview.

## Requirements

- Python 3.11 or newer
- PostgreSQL for production (SQLite is supported for local development)
- Dependencies in `requirements.txt`

## Local setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Set a local secret key and start the app:

```bash
# Linux/macOS
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python app.py
```

On Windows PowerShell:

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python app.py
```

Open http://127.0.0.1:5000.

## Production configuration

Configure these environment variables in the hosting provider:

- `SECRET_KEY`: at least 32 random characters; never commit the production value.
- `DATABASE_URL`: PostgreSQL connection string. Do not rely on local SQLite storage on an ephemeral hosting filesystem.
- `RATELIMIT_STORAGE_URI`: use a shared Redis-compatible store for consistent rate limits across multiple application workers.
- `UPLOAD_PATH` and `PRIVATE_UPLOAD_PATH`: durable storage locations, or replace local disk with object storage before scaling to multiple instances.
- `APP_ENV=production`: enables production cookie settings; Render's `RENDER` environment flag also activates production mode.

Run with Gunicorn:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT
```

## Security controls currently implemented

- Werkzeug password hashing; passwords are never stored in plaintext.
- Signed Flask sessions with HTTP-only, SameSite=Lax cookies and Secure cookies in production.
- Session clearing on login and logout.
- Same-origin validation for state-changing HTTP requests.
- Login, signup, and password-reset request throttling.
- Generic invalid-login messages.
- Parameterized SQL queries and SQLite foreign-key enforcement.
- Server-side role check for the admin page; public signup cannot grant admin.
- Randomized media filenames, private message-attachment storage, and participant checks for private attachments.
- Block relationships are applied to feeds, search, follows, direct messages, inbox lists, private media, and post interactions.
- Upload request size limit of 50 MB.

## Known limitations / before public launch

- Email verification and secure password recovery are not implemented.
- Multi-factor authentication and user-facing session/device management are not implemented.
- The default rate-limit backend is process-local memory. Configure `RATELIMIT_STORAGE_URI` to a shared Redis service for multi-worker or multi-instance production.
- Upload validation currently checks filename extensions, not the actual media file signature. Add content inspection, malware scanning, and safe image/video transcoding before accepting untrusted public uploads at scale.
- The ten-minute video duration rule is currently enforced in the browser only; server-side media probing is still required.
- Local upload folders are not shared across multiple instances. Use durable object storage and signed/private delivery for production scale.
- Feed and comment queries need pagination and query optimization before large-scale traffic.
- The Live page currently provides a local camera preview and shareable room link; it is not a multi-user live-streaming service.
- Backups, restore drills, monitoring, alerting, privacy/data export/deletion workflows, and a formal incident-response process still need deployment-level setup.

## Tests and security checks

```bash
pytest -q
pip-audit -r requirements.txt
```

GitHub Actions runs the test suite, dependency audit, and CodeQL analysis for pushes and pull requests targeting `main`.
