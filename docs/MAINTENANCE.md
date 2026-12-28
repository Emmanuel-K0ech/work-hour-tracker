# Work Hour Tracker — Maintenance Guide

**Application version:** 1.0.0
**Last updated:** December 28, 2026

## 1. System Overview

Work Hour Tracker consists of five operational components:

| Component          | Platform                 |
| ------------------ | ------------------------ |
| Mobile application | Standalone Android APK   |
| Backend            | FastAPI on Railway       |
| Database           | SQLite persistent volume |
| AI assistant       | OpenAI Responses API     |
| Source code        | GitHub                   |

The installed Android application operates independently of the development computer.

## 2. Maintenance Schedule

| Frequency                | Task                                                         |
| ------------------------ | ------------------------------------------------------------ |
| Weekly                   | Create and verify a database backup                          |
| Weekly                   | Review Railway and OpenAI usage                              |
| Monthly                  | Store an encrypted backup on a separate device               |
| Monthly                  | Review dependency security advisories                        |
| Before deployment        | Back up the database and run regression tests                |
| Before an Android update | Verify signing credentials and increment version information |
| After deployment         | Verify authentication and core application functionality     |

## 3. Hosting and Cost Management

The application is intended to operate with a $0 monthly cloud hosting subscription.

OpenAI API consumption is billed separately.

### Railway Configuration

- Deployment source: GitHub main branch
- Root directory: `/backend`
- Persistent volume: `/data`
- Database path: `/data/timetracker.db`
- Serverless sleeping: Enabled
- Application workers: One

Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1
```

### Hosting Status

As of December 28, 2026, the backend is operating under Railway's trial allowance.

Permanent Free plan operation has not yet been verified.

The expected trial expiration is approximately January 11, 2027.

Before the trial expires:

1. Create a verified independent database backup.
2. Review the workspace subscription and usage.
3. Confirm the availability of the permanent Free plan.
4. Verify that the service fits the applicable resource limits.
5. Transition to the Free plan when available or required.
6. Verify that the database volume and environment variables remain intact.
7. Redeploy if necessary.
8. Test the installed Android application.

Do not upgrade to a paid hosting subscription without explicit approval.

### Resource Monitoring

Monitor the following through the Railway dashboard:

- CPU consumption
- Memory consumption
- Persistent storage
- Network usage
- Remaining usage credits
- Deployment status

Review current provider limits and pricing periodically because hosting policies may change.

## 4. Database Backup

### Database Locations

Production database:

```text
/data/timetracker.db
```

Default local development database:

```text
backend/app/timetracker.db
```

Production and local development databases are separate.

### Automated Backup

The maintainer's private backup script is stored outside the Git repository.

Run:

```bash
~/tracker-backups/backup-railway.sh
```

The script:

1. Connects to the Railway service using SSH.
2. Creates a consistent SQLite snapshot.
3. Downloads the snapshot to local storage.
4. Compares SHA-256 checksums.
5. Verifies SQLite integrity.
6. Displays record counts and calculated totals.
7. Secures the downloaded file.

Successful execution ends with:

```text
BACKUP SUCCESSFUL
Location: /path/to/backup.db
SHA-256: ...
```

The script requires Railway CLI authentication, an authorized SSH key, Python, and access to the deployed service.

The remote Python executable path may change after infrastructure updates.

If SSH cannot connect, wake the service by opening the mobile application and retry.

### Backup Storage

Local backup directory:

```text
~/tracker-backups/
```

Recommended permissions:

```bash
chmod 700 ~/tracker-backups

find ~/tracker-backups -type f -exec chmod 600 {} \;
```

If necessary, restore executable permission on the backup script:

```bash
chmod 700 ~/tracker-backups/backup-railway.sh
```

Database backups must never be committed to GitHub.

Keep an additional encrypted copy on a separate device to protect against computer failure or loss.

### Backup Retention

Recommended retention policy:

- Four most recent weekly backups.
- Three most recent monthly backups.
- A verified backup before each significant deployment or infrastructure change.

The backup script does not automatically delete old snapshots.

Periodically review local and remote storage consumption. Delete obsolete snapshots only after confirming that newer independent backups are valid.

Never delete the active production database.

## 5. Database Recovery

### Verify a Backup

Replace the example filename with the selected backup:

```bash
python3 - <<'PY'
import sqlite3
from pathlib import Path

backup = Path.home() / "tracker-backups/backup_FILENAME.db"

with sqlite3.connect(
    f"file:{backup}?mode=ro", uri=True
) as conn:
    print("Integrity:", conn.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0])

    print("Records:", conn.execute(
        "SELECT COUNT(*) FROM work_entries"
    ).fetchone()[0])
PY
```

The integrity result must be `ok`.

### Test Recovery Locally

Always restore into an isolated temporary database before attempting production recovery.

```bash
python3 - <<'PY'
import sqlite3
import tempfile
from pathlib import Path

backup = Path.home() / "tracker-backups/backup_FILENAME.db"

with tempfile.TemporaryDirectory() as directory:
    restored = Path(directory) / "restored.db"

    with sqlite3.connect(
        f"file:{backup}?mode=ro", uri=True
    ) as src:
        with sqlite3.connect(restored) as dst:
            src.backup(dst)

            integrity = dst.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            original = src.execute(
                "SELECT * FROM work_entries ORDER BY id"
            ).fetchall()

            recovered = dst.execute(
                "SELECT * FROM work_entries ORDER BY id"
            ).fetchall()

            assert integrity == "ok"
            assert original == recovered

            print("Recovery: PASS")
            print("Records restored:", len(recovered))
PY
```

### Production Recovery Procedure

If the production database becomes corrupted or unavailable:

1. Stop application writes.
2. Preserve the existing database and associated SQLite files if accessible.
3. Identify the most recent verified independent backup.
4. Validate its checksum and database integrity.
5. Perform an isolated local recovery test.
6. Prepare a replacement persistent database.
7. Restore the verified backup into the replacement database while the backend is stopped.
8. Confirm the database path and permissions.
9. Restart the backend.
10. Verify authentication, records, summaries and AI functionality.

Do not overwrite an active SQLite database while the application is running.

Production recovery must be adapted to the hosting environment and verified before execution.

Local database recovery has been tested successfully. Full production disaster recovery has not been performed.

## 6. Local Development

### Backend

From the repository root:

```bash
source venv/bin/activate

cd backend

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Local API documentation:

```text
http://localhost:8000/docs
```

### Frontend

From the repository root:

```bash
cd frontend

npx expo start --tunnel
```

The frontend requires an HTTPS backend URL.

An Expo development tunnel exposes the frontend development server; it does not automatically provide HTTPS for the FastAPI backend.

Use a separately configured secure backend tunnel or an HTTPS-enabled development deployment.

Avoid testing destructive operations against the production database.

## 7. Environment Variables

### Backend

| Variable       | Purpose                                 |
| -------------- | --------------------------------------- |
| OPENAI_API_KEY | OpenAI API authentication               |
| APP_ACCESS_KEY | Application bearer-token authentication |
| DATABASE_PATH  | Database file location                  |

### Frontend

| Variable            | Purpose               |
| ------------------- | --------------------- |
| EXPO_PUBLIC_API_URL | HTTPS backend address |

Frontend environment variables prefixed with `EXPO_PUBLIC_` are public application configuration.

Never store secret credentials in these variables.

## 8. Credential Management

The following information must remain private:

- OpenAI API key
- Application access key
- Railway account credentials
- Railway SSH private key
- Android signing keystore
- Android keystore passwords
- Database backups

### Application Access-Key Rotation

Rotate the application access key if it is exposed or suspected to be compromised.

Generate a new key:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Then:

1. Update the Railway `APP_ACCESS_KEY` variable.
2. Update the private local backend environment file.
3. Redeploy the backend.
4. Confirm that the previous key is rejected.
5. Confirm that the new key is accepted.
6. Sign in again on the mobile application.

An Android rebuild is not required when rotating the application access key.

### OpenAI API-Key Rotation

If the OpenAI API key is compromised:

1. Revoke the compromised key.
2. Generate a replacement key.
3. Update the backend environment variables.
4. Redeploy the backend.
5. Test the AI assistant.
6. Review API usage for unauthorized activity.

## 9. AI Usage and Cost Control

The backend implements the following application-level limits:

| Control                                  | Limit            |
| ---------------------------------------- | ---------------- |
| General API requests                     | 60 per minute    |
| AI requests                              | 5 per minute     |
| AI daily requests                        | 100 per day      |
| Concurrent AI requests                   | One              |
| OpenAI calls per agent execution         | Five             |
| Tool calls per agent execution           | Ten              |
| Maximum output tokens per model response | 1,000            |
| Maximum AI message length                | 2,000 characters |

These limits help reduce accidental excessive consumption.

They are not a guaranteed financial spending cap.

In-memory counters may reset when the backend sleeps, restarts or redeploys.

Review actual usage through the OpenAI dashboard.

## 10. Troubleshooting

| Problem                    | Possible cause                               | Recommended action                                            |
| -------------------------- | -------------------------------------------- | ------------------------------------------------------------- |
| Application cannot connect | Sleeping backend or network issue            | Check internet access, wait for the backend to wake and retry |
| Authentication fails       | Invalid or rotated access key                | Verify the current key and sign in again                      |
| HTTP 401                   | Missing or invalid credentials               | Reauthenticate                                                |
| HTTP 422                   | Invalid request data                         | Check dates, hours and hourly rates                           |
| HTTP 429                   | Request limit reached                        | Wait before retrying                                          |
| Duplicate entry rejected   | Date already exists                          | Retrieve or update the existing entry                         |
| AI assistant unavailable   | API quota, credentials or provider error     | Review backend logs and OpenAI usage                          |
| Records appear missing     | Incorrect database path or volume            | Verify DATABASE_PATH and persistent volume                    |
| Backend deployment fails   | Dependency or configuration issue            | Review Railway build and deployment logs                      |
| APK update fails           | Signing key or version conflict              | Verify package identity, signing credentials and version code |
| Backup script fails        | SSH, authentication or remote Python changes | Verify CLI access and remote executable path                  |

Avoid repeated AI write requests after an uncertain response. Check whether the original operation succeeded before retrying.

## 11. Backend Updates

Before modifying the deployed backend:

1. Create a verified database backup.
2. Develop and test changes locally.
3. Run isolated regression tests.
4. Review changes for credentials and personal information.
5. Commit and push approved changes.
6. Monitor the Railway deployment.
7. Verify core application functionality.

The Android APK does not need to be rebuilt for backward-compatible backend changes.

If a deployment introduces a problem, consider rolling back to the previous working deployment.

A code rollback does not automatically restore database contents or reverse database schema changes.

## 12. Android Application Updates

Application identity:

```text
com.k0ech.workhourtracker
```

Initial release:

```text
Version: 1.0.0
Android version code: 1
```

Before generating an updated APK:

1. Preserve the existing Android package identity.
2. Confirm access to the original signing credentials.
3. Update the application version in `app.json`.
4. Increment the Android version code.
5. Verify the backend URL.
6. Run frontend validation.
7. Commit the approved changes.

Validation commands:

```bash
cd frontend

npx expo-doctor
npx tsc --noEmit
```

Build command:

```bash
npx eas-cli@latest build --platform android --profile preview
```

Install the updated APK over the existing application and verify authentication, data retrieval and all primary screens.

Using the same package identity and signing key allows compatible Android updates without requiring the existing application to be uninstalled.

Keep signing credentials backed up securely.

## 13. Regression Testing

The backend includes an isolated regression test script.

From the backend directory, with the virtual environment activated:

```bash
python -m app.tests.test_regression
```

Inspect the test configuration before execution to confirm that it uses an isolated database.

Do not run older database test scripts against production or personal records without first reviewing their behavior.

Frontend validation:

```bash
cd frontend

npx expo-doctor
npx tsc --noEmit
```

Run the frontend commands from the repository root.

### Post-Deployment Acceptance Checklist

- [ ] Application launches successfully.
- [ ] Valid access key is accepted.
- [ ] Invalid access key is rejected.
- [ ] Existing records remain accessible.
- [ ] Dashboard loads correctly.
- [ ] Work history loads correctly.
- [ ] Earnings summary calculates correctly.
- [ ] AI assistant retrieves records correctly.
- [ ] Authentication persists after reopening.
- [ ] Light and dark modes remain functional.
- [ ] Backend resource usage remains acceptable.

Use read-only operations for routine production verification. Perform write-operation tests in an isolated environment.

## 14. Repository Security

Before publishing changes, run:

```bash
git status --short
git diff --check
```

Review staged changes before committing:

```bash
git diff --cached
```

Never publish:

- Environment files containing secrets
- SQLite databases
- Database backups
- SSH private keys
- Android signing credentials
- Personal financial records
- Screenshots containing unapproved personal information

If a secret is accidentally committed, rotate or revoke it immediately. Removing the file from the latest commit alone does not remove it from Git history.

## 15. Release Management

Use semantic versioning:

```text
MAJOR.MINOR.PATCH
```

- MAJOR: Breaking application changes.
- MINOR: Backward-compatible new functionality.
- PATCH: Backward-compatible fixes.

Document each release with:

- Version number
- Release date
- Changes introduced
- Testing results
- Known limitations
- Installation or upgrade instructions

Preserve a private copy of each important signed APK.

The personal-use APK should not be publicly distributed without reviewing its embedded backend configuration and intended access model.

## 16. Outstanding Maintenance Items

- [ ] Confirm permanent Railway Free plan operation.
- [ ] Verify application functionality after the trial transition.
- [ ] Maintain independent encrypted off-device backups.
- [ ] Periodically review backup retention.
- [ ] Review frontend and backend dependency advisories.
- [ ] Consider stricter CORS configuration in a future security update.
- [ ] Consider persistent rate limiting if application usage expands.

These items do not prevent completion of the current single-user MVP.

## 17. Maintenance Principles

- Protect existing records before making changes.
- Prefer small, tested changes.
- Never expose private credentials.
- Avoid unnecessary infrastructure costs.
- Preserve backward compatibility where possible.
- Verify functionality after deployment.
- Keep documentation aligned with the implemented application.

The objective is to maintain a reliable personal work-tracking application without unnecessary complexity or recurring hosting subscription costs.
