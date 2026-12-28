# Shared AI Calendar

**A multi-user, AI-accessible calendar with real-time Google Calendar synchronization, conflict detection, and natural-language scheduling through the Model Context Protocol (MCP).**

[![Frontend](https://img.shields.io/badge/Frontend-Next.js-black)](https://nextjs.org/)
[![Backend](https://img.shields.io/badge/Backend-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Database](https://img.shields.io/badge/Database-MongoDB%20Atlas-47A248)](https://www.mongodb.com/atlas)
[![Integration](https://img.shields.io/badge/AI%20Integration-MCP-blueviolet)](https://modelcontextprotocol.io/)

**Live Application:** https://shared-ai-calendar.vercel.app/  
**Backend API:** https://shared-ai-calendar-api.onrender.com/  
**API Documentation:** https://shared-ai-calendar-api.onrender.com/docs  
**MCP Endpoint:** https://shared-ai-calendar-api.onrender.com/mcp/                                                                                                
**Demo Video:** https://youtu.be/_rNyHHsrYjw

---

## 1. Overview

Shared AI Calendar is a cloud-native collaborative scheduling application that allows multiple Google users to manage a common calendar through both a dedicated web interface and an AI assistant.

The system integrates Google Calendar as its scheduling source of truth, FastAPI as the backend, MongoDB Atlas for secure credential persistence and audit metadata, and a remote MCP server that exposes calendar operations to Claude.

Users can:

- Authenticate using their Google accounts.
- Access a shared Google Calendar.
- View events created by other authorized users.
- Create, update, and delete calendar events.
- Detect scheduling conflicts before booking.
- Receive alternative available time slots.
- Manage their calendar through natural-language instructions in Claude.
- See changes reflected across Google Calendar, the web application, and the AI interface.

**The central design principle:** AI does not independently manage calendar state. It invokes authenticated MCP tools, while the backend enforces scheduling rules and communicates with Google Calendar.

---

## 2. Problem Statement

Traditional calendar applications allow users to manage their own schedules, but collaborative scheduling becomes difficult when multiple people share the same calendar.

Common problems include:

- Accidental double-booking.
- Lack of visibility into other users' commitments.
- Manual coordination to find available time slots.
- Changes made through different interfaces not appearing consistently.
- AI assistants lacking a secure, structured interface for calendar operations.

This project addresses these problems through a centralized scheduling backend, shared Google Calendar integration, conflict-aware event management, and an AI-accessible MCP interface.

---

## 3. Key Features

### Collaborative Google Calendar

- Google OAuth 2.0 authentication.
- Multiple authorized Google accounts.
- Shared calendar access and event synchronization.
- Event ownership attribution.
- Google Calendar remains the source of truth.

### Intelligent Conflict Detection

- Detects overlapping events before creation or modification.
- Uses timezone-aware datetime comparisons.
- Allows back-to-back events.
- Excludes the event being edited from its own conflict checks.
- Returns conflicting events with relevant scheduling information.

### Alternative Slot Suggestions

When a requested time is unavailable, the backend searches for alternative slots.

- Checks availability against existing calendar events.
- Respects configured working hours.
- Uses a 30-minute scheduling interval.
- Returns multiple available alternatives.
- Supports searching subsequent days when the requested day is full.

### AI-Powered Calendar Management

The remote MCP server exposes calendar functionality to Claude.

Users can issue natural-language commands such as:

- "Show my calendar events for tomorrow."
- "Schedule a one-hour meeting at 3 PM."
- "Move the architecture review to 4:30 PM."
- "Delete the test meeting."
- "Schedule this meeting at 11:30 AM, but find another slot if there's a conflict."

Claude acts as the conversational interface. The backend performs the actual calendar operations and enforces the scheduling rules.

### Dedicated Web Interface

- Google sign-in.
- Calendar day/week views.
- Event creation, editing, and deletion.
- Event ownership indicators.
- Conflict warnings.
- Alternative slot selection.
- Automatic refresh of calendar data.

The frontend deliberately does not include a separate AI chatbot. AI scheduling is handled through the MCP integration.

---

## 4. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI |
| Authentication | Google OAuth 2.0 |
| Calendar Integration | Google Calendar API |
| Database | MongoDB Atlas |
| Credential Protection | Encrypted OAuth credentials |
| AI Integration | Model Context Protocol |
| MCP Client | Claude |
| Backend Hosting | Render |
| Frontend Hosting | Vercel |
| Version Control | Git, GitHub |

---

## 5. System Architecture

```mermaid
flowchart TB
    U1["Google User A"]
    U2["Google User B"]

    subgraph Clients
        FE["Next.js Frontend"]
        CLAUDE["Claude AI Assistant"]
    end

    subgraph Backend["FastAPI Backend - Render"]
        AUTH["Google OAuth"]
        API["Calendar REST API"]
        CONFLICT["Conflict Detection"]
        SLOTS["Alternative Slot Finder"]
        MCP["Remote MCP Server"]
    end

    DB[("MongoDB Atlas")]
    GC["Shared Google Calendar"]

    U1 --> FE
    U2 --> FE
    FE --> AUTH
    FE --> API

    CLAUDE -->|"HTTPS /mcp + Bearer Auth"| MCP
    MCP --> API

    API --> CONFLICT
    CONFLICT --> SLOTS
    API --> GC

    AUTH --> DB
    API --> DB
```

### Architecture Explanation

**Frontend:** Provides the user-facing calendar interface and communicates with the backend through REST APIs.

**Backend:** Handles authentication, event operations, scheduling validation, conflict detection, alternative slot generation, and audit-related operations.

**Google Calendar:** Stores the actual calendar events and acts as the source of truth.

**MongoDB Atlas:** Persists encrypted OAuth credentials and associated user/audit metadata.

**MCP Server:** Exposes calendar operations as structured tools over HTTPS using Streamable HTTP. Claude invokes these tools to interact with the calendar.

---

## 6. MCP Integration

The application exposes a remote Model Context Protocol server at:

`https://shared-ai-calendar-api.onrender.com/mcp/`

The server exposes four tools:

| Tool | Description |
|---|---|
| `list_events` | Retrieves events within an ISO 8601 datetime range. |
| `create_event` | Creates an event after checking scheduling conflicts. |
| `update_event` | Updates an existing event with conflict validation. |
| `delete_event` | Deletes an event using its Google Calendar event ID. |

### MCP Authentication

The MCP endpoint uses Bearer token authentication.

Each configured token maps to an authorized Google account.

The backend resolves the authenticated identity before allowing a calendar operation. This prevents unauthenticated clients from accessing calendar data.

### Connecting Claude

1. Open Claude and navigate to Settings → Connectors.
2. Add a custom connector.
3. Enter the MCP endpoint:

   `https://shared-ai-calendar-api.onrender.com/mcp/`

4. Configure API key authentication.
5. Set the authorization header to:

   `Authorization: Bearer YOUR_MCP_TOKEN`

6. Connect and enable the calendar tools.

The MCP token must be generated securely and configured on the backend. Never commit it to source control or share it publicly.

---

## 7. Project Structure

```text
shared-ai-calendar/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── auth.py
│   │   │       ├── events.py
│   │   │       ├── conflicts.py
│   │   │       ├── slots.py
│   │   │       └── health.py
│   │   │
│   │   ├── security/
│   │   │   └── mcp_auth.py
│   │   │
│   │   ├── services/
│   │   │   ├── event_service.py
│   │   │   ├── conflict_engine.py
│   │   │   ├── slot_finder.py
│   │   │   └── oauth_service.py
│   │   │
│   │   ├── repositories/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   ├── types/
│   ├── package.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

*The tree illustrates the major architectural modules. Refer to the repository for the exact current file layout.*

---

## 8. Local Development Setup

### Prerequisites

Install the following:

- Python 3.11 or newer.
- Node.js and npm.
- Git.
- A Google Cloud project.
- A MongoDB Atlas database.
- A Google account with access to the shared calendar.

### Step 1: Clone the Repository

```bash
git clone https://github.com/harshraj-labs/shared-ai-calendar.git

cd shared-ai-calendar
```

### Step 2: Configure Google Cloud

1. Create a project in Google Cloud Console.
2. Enable the Google Calendar API.
3. Configure the OAuth consent screen.
4. Create an OAuth 2.0 Web Client ID.
5. Configure the authorized JavaScript origins and redirect URIs.
6. Add the Google accounts that need access as OAuth test users if the application is in Testing mode.

For local development, configure the appropriate frontend origin and backend OAuth callback URI.

Create a shared calendar in Google Calendar and grant the second account permission to make changes to events.

### Step 3: Configure the Backend

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as the reference.

Configure the required values, including:

| Variable | Purpose |
|---|---|
| `GOOGLE_CLIENT_ID` | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Google OAuth client secret |
| `GOOGLE_REDIRECT_URI` | OAuth callback URL |
| `MONGODB_URI` | MongoDB Atlas connection string |
| `ENCRYPTION_KEY` | Key used for credential encryption |
| `SESSION_SECRET` | Session signing secret |
| `MCP_USER_TOKENS` | MCP token-to-user mapping |
| `FRONTEND_URL` | Allowed frontend origin |

Use the exact variable names defined in the current backend configuration and `.env.example`.

**Never commit `.env` files, OAuth secrets, encryption keys, or MCP tokens.**

Start the backend:

```bash
uvicorn app.main:app --reload
```

The backend should now be accessible at:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

### Step 4: Configure the Frontend

Open a second terminal:

```bash
cd frontend

npm install
```

Create a `.env.local` file.

Configure:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Start the frontend:

```bash
npm run dev
```

Open:

`http://localhost:3000`

### Step 5: Authenticate Both Users

1. Sign in using the first Google account.
2. Complete the OAuth consent flow.
3. Sign in using the second authorized Google account.
4. Verify that both accounts can access the shared calendar.
5. Create an event using one account and verify that it appears for the other.

---

## 9. Environment Configuration and Deployment

The application is deployed using:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend and MCP server | Render |
| Database | MongoDB Atlas |
| Calendar | Google Calendar API |

### Backend Deployment

1. Connect the GitHub repository to Render.
2. Configure the backend service to build using its Dockerfile.
3. Add all required environment variables through the Render dashboard.
4. Configure the production Google OAuth redirect URI.
5. Configure the production frontend origin.
6. Configure the MCP token mapping.
7. Deploy the backend.

### Frontend Deployment

1. Import the repository into Vercel.
2. Configure the frontend root directory.
3. Set the production environment variable:

```env
NEXT_PUBLIC_API_BASE_URL=https://shared-ai-calendar-api.onrender.com
```

4. Deploy the frontend.

### Production OAuth Configuration

The Google OAuth client must include the production callback URL:

`https://shared-ai-calendar-api.onrender.com/auth/callback`

Ensure that the OAuth client, frontend origin, and backend CORS configuration agree with the deployed URLs.

---

## 10. Conflict Detection and Scheduling Logic

The scheduling engine uses timezone-aware datetime comparisons.

Two events overlap when:

```python
start_a < end_b and start_b < end_a
```

This allows consecutive events without treating them as conflicts.

For example:

| Event | Time |
|---|---|
| Meeting A | 10:00–11:00 |
| Meeting B | 11:00–12:00 |
| Meeting C | 10:30–11:30 |

Meeting A and Meeting B are valid consecutive bookings.

Meeting C conflicts with both.

### Conflict Handling Workflow

1. Receive the requested event details.
2. Normalize and validate the datetime values.
3. Retrieve existing calendar events.
4. Compare the requested interval against existing events.
5. If no conflict exists, proceed with the operation.
6. If a conflict exists, reject the requested booking.
7. Search for alternative available slots.
8. Return the conflicts and suggested alternatives to the caller.

The same validation principles apply when updating existing events, with the current event excluded from its own conflict checks.

---

## 11. Testing

Run the backend automated test suite:

```bash
cd backend

python -m pytest -v
```

The test suite covers the scheduling logic, including:

- Overlapping event detection.
- Non-overlapping events.
- Back-to-back events.
- Invalid datetime intervals.
- Timezone-awareness validation.
- Alternative slot generation.
- Scheduling availability.

### Manual Integration Test Checklist

| Test | Expected Behaviour |
|---|---|
| Google OAuth | Authorized users can sign in. |
| Shared calendar | Both users see shared events. |
| Event creation | New events appear in Google Calendar. |
| Event editing | Changes are synchronized. |
| Event deletion | Deleted events disappear. |
| Conflict detection | Overlapping bookings are rejected. |
| Alternative slots | Available alternatives are returned. |
| MCP initialization | Claude connects to the remote server. |
| MCP tool discovery | All four calendar tools are available. |
| MCP event listing | Claude retrieves calendar events. |
| MCP event creation | Claude can create events. |
| MCP event editing | Claude can update events. |
| MCP event deletion | Claude can delete events. |
| MCP authentication | Unauthorized requests are rejected. |

---

## 12. Security Considerations

Security is an important part of the application architecture.

- Google OAuth 2.0 is used for user authentication.
- OAuth credentials are persisted in MongoDB with sensitive credential fields encrypted.
- MCP requests require Bearer token authentication.
- MCP tokens are mapped to authorized Google identities.
- CORS is configured for the frontend origin.
- Session cookies use secure production settings.
- Secrets are managed through environment variables.
- Calendar operations are performed through the authenticated backend rather than directly by the AI client.

**Important:** Production deployments must use unique secrets, HTTPS, restricted database access, and properly configured OAuth credentials.

---

## 13. Design Decisions

### Google Calendar as the Source of Truth

Rather than maintaining a separate competing event database, the application uses Google Calendar for actual event storage.

This reduces synchronization complexity and ensures changes made through Google Calendar can be reflected in the application.

### MongoDB for Credential Persistence

MongoDB stores encrypted OAuth credentials and user-related metadata. It is not used as a replacement for Google Calendar event storage.

### MCP Instead of Direct AI-to-Database Access

The AI assistant never receives direct database access.

Instead, Claude calls structured MCP tools exposed by the backend. This creates a controlled boundary between natural-language interaction and application operations.

### Backend-Owned Scheduling Logic

Conflict detection and alternative slot generation are handled by deterministic backend code rather than relying on the AI model to calculate availability.

This improves consistency and prevents the AI assistant from independently inventing available time slots.

---

## 14. Known Limitations

- Google OAuth applications in Testing mode may have refresh-token and test-user restrictions.
- Render's free hosting tier may introduce cold-start delays.
- Browser privacy settings may block cross-site session cookies and interfere with authentication.
- Scheduling checks can still encounter race conditions if multiple clients attempt to book the same free interval concurrently. A stronger production-grade implementation would require atomic booking coordination or distributed locking.
- The MCP integration currently exposes the four calendar operations listed above.

These are relevant considerations when extending the project beyond the assessment environment.

---

## 15. Future Improvements

Potential extensions include:

- Atomic reservation handling to prevent concurrent double-booking.
- Real-time event updates using WebSockets or server-sent events.
- More advanced recurring-event support.
- Configurable working hours per user.
- Calendar permission and role management.
- Improved audit history and operational monitoring.
- Automated integration tests against isolated Google test calendars.
- More robust token rotation and credential lifecycle management.

---

## 16. Demo and Evaluation

The project can be evaluated through three synchronized interfaces:

1. **Claude:** Natural-language scheduling through MCP.
2. **Google Calendar:** The underlying shared calendar.
3. **Custom Frontend:** The dedicated calendar interface.

Recommended demonstration sequence:

1. Sign in using both Google accounts.
2. Display the shared calendar.
3. Create an event using Claude.
4. Show the event appearing in Google Calendar and the frontend.
5. Update the event through Claude.
6. Trigger a conflict using the second account.
7. Show the backend-generated alternative slots.
8. Select an alternative and verify the booking.
9. Delete an event and verify synchronization.

This demonstrates the complete workflow across authentication, backend scheduling logic, AI integration, and frontend synchronization.

---

## 17. Author

**Harsh Raj**  
B.Tech — Computer Science & Engineering

- GitHub: https://github.com/harshraj-labs
- LinkedIn: https://linkedin.com/in/harshrajlabs

---

## License

This project was developed as part of a Cloud Native AI Software Engineer Internship assessment.

Add a license file if you intend to distribute the project under an open-source license.
