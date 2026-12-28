# Work Hour Tracker

**An AI-powered mobile application for tracking work hours, managing work records, and calculating earnings.**

Work Hour Tracker is a full-stack Android application built with React Native, Expo, FastAPI, SQLite, and the OpenAI API. It combines conventional work tracking with a natural-language AI assistant that interacts with application data through controlled backend tools.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Platform](https://img.shields.io/badge/platform-Android-green)
![Backend](https://img.shields.io/badge/backend-FastAPI-009688)
![License](https://img.shields.io/badge/license-MIT-blue)

## Project Status

The v1.0.0 MVP has been developed, deployed, and successfully tested as a standalone Android application.

- Cloud-hosted backend
- Persistent database storage
- Authenticated API access
- Integrated AI assistant
- Signed Android APK
- Verified database backup and recovery
- Independent operation without Expo Go or a development computer

The application is designed for personal, single-user use. Permanent free-tier hosting verification remains pending.

## Features

### Work Entry Management

- Record work dates, hours worked, and hourly rates.
- Prevent duplicate entries for the same date.
- Retrieve historical work records.
- Update existing records through the AI assistant.
- Validate work-entry information before storage.

### Dashboard

- Display hours worked today.
- Display estimated daily earnings.
- View recent work entries.
- Automatically refresh records when returning to relevant screens.

### Earnings Summary

- Select a custom date range.
- Calculate total hours worked.
- Calculate estimated earnings.
- Display results rounded to two decimal places.

### AI Assistant

Interact with work records using natural-language requests.

Example requests:

- "Record 8 hours today at $15 per hour."
- "How many hours did I work this month?"
- "How much did I earn last week?"
- "Show my work entry for December 15."
- "Update yesterday's entry to 7 hours."

The assistant uses OpenAI function calling to execute supported application operations rather than inventing work-record information.

### Mobile Experience

- Standalone Android application.
- Custom application icon and splash screen.
- Persistent authentication sessions.
- Light and dark mode support.
- Mobile-friendly navigation.
- Remote access over Wi-Fi or mobile data.

## System Architecture

```mermaid
flowchart TD
    U[User] --> M[Android Application]
    M --> F[React Native / Expo]
    F -->|HTTPS and Bearer Token| API[FastAPI Backend]

    subgraph Railway Cloud
        API --> V[Authentication and Validation]
        V --> S[Service Layer]
        V --> A[AI Agent]
        A --> T[Application Tools]
        T --> S
        S --> DB[(SQLite Persistent Volume)]
    end

    A <-->|Responses API| O[OpenAI]
    DB -.->|Verified Backup| B[Independent Local Storage]
```

The frontend handles user interaction and API communication. The backend manages authentication, validation, business logic, database operations, and AI orchestration.

The OpenAI API key remains exclusively on the backend.

## Technology Stack

| Layer                     | Technology           |
| ------------------------- | -------------------- |
| Mobile frontend           | React Native, Expo   |
| Programming languages     | TypeScript, Python   |
| Navigation                | Expo Router          |
| Secure credential storage | Expo SecureStore     |
| Backend framework         | FastAPI              |
| API server                | Uvicorn              |
| Request validation        | Pydantic             |
| Database                  | SQLite               |
| AI integration            | OpenAI Responses API |
| AI model                  | GPT-4o-mini          |
| Cloud hosting             | Railway              |
| Android build and signing | Expo EAS Build       |
| Version control           | Git and GitHub       |

## Project Structure

```text
work-hour-tracker/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── config.py
│   │   ├── ai.py
│   │   ├── tools.py
│   │   ├── services/
│   │   │   └── entry.py
│   │   └── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── assets/
│   ├── src/
│   │   ├── app/
│   │   │   ├── (tabs)/
│   │   │   ├── login.tsx
│   │   │   ├── add-entry.tsx
│   │   │   └── _layout.tsx
│   │   ├── components/
│   │   ├── constants/
│   │   ├── context/
│   │   ├── hooks/
│   │   └── services/
│   │       ├── api.ts
│   │       └── auth.ts
│   ├── app.json
│   ├── eas.json
│   └── package.json
│
├── .gitignore
├── LICENSE
└── README.md
```

## Database Design

The application uses a SQLite database containing a `work_entries` table.

| Column       | Data type | Description                           |
| ------------ | --------- | ------------------------------------- |
| id           | INTEGER   | Primary key                           |
| date         | TEXT      | Unique work date in YYYY-MM-DD format |
| hours_worked | REAL      | Number of hours worked                |
| hourly_rate  | REAL      | Hourly pay rate                       |

The current data model supports one work entry per date.

Database operations use parameterized SQL queries, input validation, and a unique date constraint to maintain data integrity.

In the deployed environment, the database is stored on a persistent Railway volume so that records can survive application redeployments.

## API Endpoints

All work-record and AI endpoints require bearer-token authentication.

| Method | Endpoint          | Description                     |
| ------ | ----------------- | ------------------------------- |
| POST   | `/entries`        | Create a work entry             |
| GET    | `/entries`        | Retrieve all entries            |
| GET    | `/entries/{date}` | Retrieve an entry by date       |
| PUT    | `/entries/{date}` | Update an existing entry        |
| GET    | `/summary`        | Generate a date-range summary   |
| POST   | `/agent`          | Process an AI assistant request |

### Example Work Entry

```json
{
  "date": "2026-09-02",
  "hours_worked": 8,
  "hourly_rate": 15
}
```

### Example Summary Request

```http
GET /summary?start_date=2026-09-01&end_date=2026-09-30
```

### Example AI Request

```json
{
  "message": "How many hours did I work this month?"
}
```

Authenticated requests include the following HTTP header:

```http
Authorization: Bearer YOUR_ACCESS_KEY
```

FastAPI interactive API documentation is available at `/docs`.

## AI Assistant Architecture

The AI assistant is implemented on the backend using the OpenAI Responses API and function calling.

```mermaid
sequenceDiagram
    participant U as User
    participant F as Mobile App
    participant B as FastAPI
    participant O as OpenAI
    participant D as SQLite

    U->>F: Natural-language request
    F->>B: Authenticated API request
    B->>O: Message and available tools
    O-->>B: Tool call
    B->>D: Validated database operation
    D-->>B: Operation result
    B->>O: Tool result
    O-->>B: Natural-language response
    B-->>F: API response
    F-->>U: Display response
```

Supported application tools:

| Tool         | Purpose                      |
| ------------ | ---------------------------- |
| save_entry   | Create a work entry          |
| get_entries  | Retrieve work history        |
| get_entry    | Retrieve an entry by date    |
| update_entry | Update an existing entry     |
| get_summary  | Calculate hours and earnings |

The backend controls which tools the model can request and validates application operations before execution.

AI requests are subject to rate limits, tool-call limits, API-call limits, and response-size constraints.

## Security

The application implements several security safeguards appropriate for its single-user MVP scope:

- Bearer-token authentication.
- HTTPS enforcement in the mobile API client.
- Secure access-key storage using Expo SecureStore.
- Server-side OpenAI API key management.
- Automatic session invalidation when credentials are rejected.
- Backend input validation.
- Parameterized SQL queries.
- Duplicate-entry prevention.
- API and AI request rate limiting.
- Restricted AI tool execution.
- Environment-based configuration.
- Exclusion of database files and secrets from version control.

The backend validates working hours, hourly rates, dates, and AI message lengths.

This application has not undergone an independent security audit and should not be considered a hardened multi-user production system.

## Getting Started

### Prerequisites

- Python 3.12 or compatible newer version
- Node.js and npm
- Git
- Expo-compatible development environment
- OpenAI API key for AI functionality

### 1. Clone the Repository

```bash
git clone https://github.com/Emmanuel-K0ech/work-hour-tracker.git
cd work-hour-tracker
```

### 2. Configure the Backend

Create a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r backend/requirements.txt
```

Generate a strong application access key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Create `backend/app/.env`:

```env
OPENAI_API_KEY=your_openai_api_key
APP_ACCESS_KEY=your_generated_access_key
```

Never commit actual credentials to version control.

Start the backend:

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The local API documentation is available at:

```text
http://localhost:8000/docs
```

The backend can be tested directly over local HTTP. However, the mobile API client requires HTTPS.

### 3. Configure the Frontend

From the project root:

```bash
cd frontend
npm ci
```

Create `frontend/.env`:

```env
EXPO_PUBLIC_API_URL=https://your-backend-domain
```

Use an HTTPS-enabled backend deployment or a secure development tunnel.

Start Expo:

```bash
npx expo start
```

For physical-device development using Expo Go:

```bash
npx expo start --tunnel
```

Sign in using the application access key configured on your backend.

## Cloud Deployment

The backend is deployed on Railway using the following configuration:

| Setting                 | Configuration        |
| ----------------------- | -------------------- |
| Source                  | GitHub repository    |
| Root directory          | backend              |
| Application server      | Uvicorn              |
| Database                | SQLite               |
| Persistent volume mount | /data                |
| Database path           | /data/timetracker.db |
| Serverless sleeping     | Enabled              |

Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1
```

Required server environment variables:

```env
OPENAI_API_KEY=your_openai_api_key
APP_ACCESS_KEY=your_application_access_key
DATABASE_PATH=/data/timetracker.db
```

The deployment is designed to minimize hosting costs through on-demand operation and low resource consumption.

Permanent free-tier operation remains subject to Railway's plan limits and usage allowances. OpenAI API usage is billed separately.

## Building the Android APK

The application uses Expo EAS Build to generate a signed standalone Android APK.

Before building your own version, configure your Expo project, Android package identity, and backend URL in `app.json` and `eas.json`.

Run the pre-build checks:

```bash
cd frontend

npx expo-doctor
npx tsc --noEmit
```

Generate the APK:

```bash
npx eas-cli@latest build --platform android --profile preview
```

The preview profile uses internal distribution and APK output.

Once the build completes, download and install the APK on an Android device.

The installed application does not require Expo Go, a running development server, or a connected computer.

## Testing and Verification

The project has undergone backend regression testing, security testing, cloud integration testing, physical-device testing, and standalone APK acceptance testing.

| Testing category                    | Result       |
| ----------------------------------- | ------------ |
| Backend regression checks           | 71/71 passed |
| Expo Doctor                         | 20/20 passed |
| TypeScript compilation              | Passed       |
| Authentication and session handling | Passed       |
| HTTPS enforcement                   | Passed       |
| Rate-limit handling                 | Passed       |
| Database migration verification     | Passed       |
| Android standalone acceptance tests | 12/12 passed |
| Database backup verification        | 6/6 passed   |
| Database recovery simulation        | 5/5 passed   |

### Standalone Application Verification

The Android application was successfully tested for:

- Installation and independent launch.
- Custom application branding.
- Authentication and session persistence.
- Work-history retrieval.
- Dashboard and summary functionality.
- AI assistant functionality.
- Operation over mobile data.
- Operation with the development computer switched off.
- Light and dark mode compatibility.

These results represent completed project testing rather than a guarantee that every possible application behavior has been tested.

## Database Backup and Recovery

The project includes an operational backup procedure that creates consistent SQLite snapshots from the live cloud database.

The backup workflow:

1. Creates a consistent SQLite snapshot.
2. Downloads the snapshot to independent local storage.
3. Compares local and remote SHA-256 checksums.
4. Verifies SQLite database integrity.
5. Checks record counts and calculated totals.
6. Restricts backup file permissions.

Database recovery has been tested using an isolated temporary database without modifying production records.

Android signing credentials have also been backed up to support future application updates.

Actual databases, backup files, private signing keys, and operational credentials are not included in this public repository.

## Screenshots

The standalone Android application features a minimalist
interface, intuitive navigation, AI-assisted work tracking,
and automatic light and dark mode support.

<table>
  <tr>
    <th>Home Dashboard</th>
    <th>Work History</th>
    <th>Earnings Summary</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/home.jpeg" width="240"></td>
    <td><img src="docs/screenshots/entries.jpeg" width="240"></td>
    <td><img src="docs/screenshots/summary.jpeg" width="240"></td>
  </tr>
  <tr>
    <th>AI Assistant</th>
    <th>Add Work Entry</th>
    <th>Dark Mode</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/assistant.jpeg" width="240"></td>
    <td><img src="docs/screenshots/add-entry.jpeg" width="240"></td>
    <td><img src="docs/screenshots/dark-mode.jpeg" width="240"></td>
  </tr>
</table>

## Known Limitations

The v1.0.0 MVP intentionally maintains a limited personal-use scope:

- Single-user authentication rather than multi-user accounts.
- One work entry per date.
- No dedicated delete-entry functionality.
- Entry updates are available through the AI assistant rather than a dedicated edit form.
- Internet connectivity is required for cloud functionality.
- Android is the verified standalone release platform.
- Authenticated web and iOS releases have not been finalized.
- Broad backend CORS configuration remains a security-hardening opportunity.
- In-memory rate limits reset when the backend restarts.
- No dedicated production monitoring platform.
- AI responses may contain errors and are not guaranteed to interpret every request correctly.
- AI operations may partially complete if a multi-step request encounters an error.
- Permanent free-tier hosting continuity remains to be verified.

## Future Enhancements

Potential future versions may introduce:

- Multiple work entries per day.
- Multiple employment profiles.
- Dedicated record editing and deletion.
- Earnings charts and analytics.
- Custom pay periods.
- CSV and PDF exports.
- Offline synchronization.
- Multi-user authentication and data isolation.
- Expanded automated testing and CI/CD.
- Notifications and reminders.

These enhancements are outside the completed v1.0.0 MVP scope.

## Project Purpose

Work Hour Tracker was developed as a practical full-stack software engineering project demonstrating:

- Requirements analysis and MVP development.
- Mobile application development.
- REST API design.
- Database modeling and persistence.
- AI integration and function calling.
- Authentication and application security.
- Cloud infrastructure and deployment.
- Software testing and validation.
- Android application packaging and distribution.
- Backup, recovery, and release management.

The project demonstrates how a traditional data-management application can be extended with an AI-powered interface while retaining application-level control over data access and execution.

## Maintenance

For operational procedures, database backup and recovery,
hosting management, troubleshooting, security, and
application updates, see the
[Maintenance Guide](docs/MAINTENANCE.md).

## License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.

## Author

**Emmanuel Kipchumba Koech**

Computer Science | Information Systems | Software Development | Cybersecurity

GitHub: [Emmanuel-K0ech](https://github.com/Emmanuel-K0ech)
