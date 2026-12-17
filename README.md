# MS365 Access Manager - MCP Server

An AI-driven tool to manage Microsoft 365 access (Teams meeting policies, SharePoint permissions) via conversational interface with Claude.

## Overview

MS365 Access Manager is an MCP (Model Context Protocol) Server that enables Claude to safely manage Microsoft 365 access with a 4-step approval flow:

1. **Propose** — Tool suggests the action
2. **Approve** — You review and approve
3. **Preview** — Tool shows exact changes (dry-run)
4. **Confirm** — You confirm the changes
5. **Execute** — Tool applies the changes

All actions are logged to an audit trail for compliance.

---

## Features

### Teams Tool
- Enable external guest access in Teams meetings
- Manage meeting policies per user
- 4-step approval flow with preview

### SharePoint Tool
- Add users to SharePoint sites
- Assign roles: Viewer, Member, Owner
- 4-step approval flow with preview

### Security
- Device Code Flow authentication (no hardcoded tokens)
- All actions require explicit user approval
- Complete audit trail (JSONL logs)
- No sensitive data stored

---

## Quick Start

### Prerequisites
- Python 3.11+ installed
- A Microsoft 365 account with at least one of these Microsoft Entra roles, depending on which tool(s) you'll use — **Global Administrator is not required**:
  - **Teams Administrator** — needed for `teams_enable_external_guests`
  - **SharePoint Administrator** (or **Groups Administrator**) — needed for `sharepoint_add_user`
  - See [docs/AZURE_SETUP.md](docs/AZURE_SETUP.md) for how to assign these roles and the official Microsoft sources behind this requirement
- Claude Pro subscription (for MCP access)

### Installation

1. **Clone or navigate to project directory:**
```bash
cd ms365-access-manager
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
# Copy the example file and fill in your own values
cp .env.example .env
```
```bash
# Edit .env and add:
AZURE_TENANT_ID=your-tenant-id
AZURE_USER_EMAIL=your-admin-email@company.com
```

**How to find your Tenant ID:**
1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to Azure Active Directory → Properties
3. Copy the **Tenant ID** value

---

## Usage

### Starting the MCP Server

```bash
cd ms365-access-manager
python main.py
```

You should see:
```
✓ MS365 Access Manager MCP Server initialized
✓ Tools available: 2
```

### Using in Claude

1. **Configure MCP in Claude Pro:**
   - Open Claude settings
   - Add this MCP server
   - Point to: `python main.py` (from project directory)

2. **In Claude chat, ask:**

```
"Habilite reuniões externas para joao@company.com"
```

Claude will:
- Propose the action
- Ask for approval
- Show preview of changes
- Ask for confirmation
- Execute and confirm success

---

## Available Tools

### `teams_enable_external_guests`

Enable external guest access in Teams for a user.

**Usage:**
```
"Enable external guests for user@company.com"
"Can maria@company.com invite external attendees to meetings?"
```

**Parameters:**
- `user_email` (required): Email of the user (e.g., user@company.com)
- `meeting_policy` (optional): Teams policy name (default: "default")
- `dry_run`: Internal - set by tool during preview
- `approval_confirmed`: Internal - set by tool after user confirmation

**Risk Level:** Low
**Impact:** User can invite external attendees to Teams meetings

---

### `sharepoint_add_user`

Add a user to a SharePoint site with specified role.

**Usage:**
```
"Add maria@company.com to the Sales site as Member"
"Grant john@company.com Owner access to Projeto Beta"
```

**Parameters:**
- `user_email` (required): Email of the user (e.g., user@company.com)
- `site_url` (required): Site name or URL (e.g., "Sales" or full URL)
- `role` (optional): Member, Owner, or Viewer (default: Member)
  - **Viewer** = Read-only access
  - **Member** = Contribute (edit) access
  - **Owner** = Full control
- `dry_run`: Internal - set by tool during preview
- `approval_confirmed`: Internal - set by tool after user confirmation

**Risk Level:** Low
**Impact:** User gets specified access to SharePoint site

---

## Audit Trail

All actions are logged to: `~/.ms365-ai/actions.log`

### Log Format (JSONL)

Each line is a valid JSON object:

```json
{
  "timestamp": "2026-12-16T21:16:04.014Z",
  "action_type": "teams_enable_external_guests",
  "user_email": "admin@company.com",
  "status": "success",
  "details": {
    "meeting_policy": "default",
    "user_email": "joao@company.com",
    "changes_made": ["Updated Teams meeting policy", "Enabled external guest participation"]
  },
  "graph_api_calls": [],
  "error": null,
  "notes": "External guest access enabled in Teams"
}
```

### Viewing Logs

```bash
# View last 10 entries
tail -10 ~/.ms365-ai/actions.log

# Parse and view as pretty JSON
cat ~/.ms365-ai/actions.log | jq .

# Count by action type
cat ~/.ms365-ai/actions.log | jq -r .action_type | sort | uniq -c
```

---

## Configuration

### Environment Variables (.env)

A template with placeholders lives in [`.env.example`](.env.example) — copy it to `.env` and fill in your own tenant.

```env
# Azure Tenant ID (required)
AZURE_TENANT_ID=12345678-1234-1234-1234-123456789012

# Admin account email (required) — needs Teams Administrator and/or
# SharePoint Administrator, not Global Admin. See docs/AZURE_SETUP.md.
AZURE_USER_EMAIL=admin@company.com

# MCP Server Configuration (optional)
MCP_HOST=localhost
MCP_PORT=8000

# Logging Configuration (optional)
LOG_DIR=~/.ms365-ai
LOG_FILE=actions.log
```

### Authentication Flow

On first run:
1. Browser opens automatically
2. Azure AD login screen appears
3. You authenticate with an account holding the role(s) listed in [Prerequisites](#prerequisites) — Teams Administrator and/or SharePoint Administrator, not Global Admin
4. Browser redirects to localhost
5. Token is obtained and cached for the session
6. Tool is ready to use

**Important:** Token is ephemeral (session-scoped). Each new session requires re-authentication.

---

## Troubleshooting

### "AZURE_TENANT_ID is not set"
- Add `AZURE_TENANT_ID` to `.env` file
- Get it from Azure Portal → Azure AD → Properties

### "Authentication failed"
- Ensure the account has the required role (Teams Administrator / SharePoint Administrator) — see [docs/AZURE_SETUP.md](docs/AZURE_SETUP.md)
- Check firewall allows localhost:8000
- Try authenticating again (timeout: ~10 minutes)

### "Permission denied" from Graph API
- Verify the account was actually granted the role for the tool you're calling (Teams Administrator for Teams, SharePoint Administrator for SharePoint) — Global Admin is not a workaround if the specific role wasn't assigned
- Wait 5-10 minutes for Graph API permissions to propagate
- Try again

### "Module not found" errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Where are the logs?
```bash
# View log location
cat ~/.ms365-ai/actions.log
# or on Windows
type %USERPROFILE%\.ms365-ai\actions.log
```

---

## Development

### Project Structure

```
ms365-access-manager/
├── src/
│   ├── server.py              # MCP server + tool routing
│   ├── auth/
│   │   └── device_code.py     # Device Code Flow auth
│   ├── audit/
│   │   └── action_logger.py   # JSONL audit logging
│   ├── models/
│   │   └── types.py           # Data types
│   └── tools/
│       ├── teams.py           # Teams tool implementation
│       └── sharepoint.py      # SharePoint tool implementation
├── tests/
│   ├── test_server.py         # Server tests
│   ├── test_teams_tool.py     # Teams tool tests
│   ├── test_sharepoint_tool.py # SharePoint tool tests
│   └── test_e2e.py            # End-to-end integration tests
├── docs/
│   ├── SPEC.md                 # Technical specification
│   ├── PLAN.md                 # Execution plan
│   ├── AZURE_SETUP.md          # Azure configuration guide
│   └── HANDOFF.md              # MVP1 handoff document
├── main.py                     # Entry point
├── requirements.txt            # Python dependencies
├── .env.example                # Config template with placeholders (committed)
├── .env                        # Your actual config (not committed)
└── README.md                   # This file
```

### Running Tests

```bash
# All tests
python -m pytest tests/ -v

# Or individual test files
python tests/test_server.py
python tests/test_teams_tool.py
python tests/test_sharepoint_tool.py
python tests/test_e2e.py
```

### Code Standards

- Python 3.11+
- Type hints where applicable
- Minimal comments (only for non-obvious logic)
- One-liner docstrings for functions
- No hardcoded secrets

---

## Security Considerations

### What's Logged
- Action type and timestamp
- User email and target email
- Site names and roles
- Status and results
- Error messages

### What's NOT Logged
- Access tokens or credentials ✓
- Passwords ✓
- Sensitive user data ✓

### Authentication Security
- Device Code Flow (browser-based, user-approved)
- No credentials stored locally ✓
- Tokens are ephemeral (session-scoped) ✓
- Each session requires re-authentication ✓

### Data Storage
- Logs stored locally only (~/.ms365-ai/)
- No cloud upload
- Audit trail is immutable (append-only JSONL)

---

## Support & Limitations

### MVP1 Limitations

This is MVP1 (Minimum Viable Product 1). Future versions may include:

- **MVP2:** More Teams tools (channel management, guest policies)
- **MVP2:** More SharePoint tools (groups, permissions management)
- **MVP2:** Web UI dashboard
- **MVP2:** Persistent state management
- **MVP2:** Multi-tenancy support

### Current Scope (MVP1)

✅ Teams: Enable external guests  
✅ SharePoint: Add user to site  
✅ Both: 4-step approval flow  
✅ Logging: JSONL audit trail  
✅ Auth: Device Code Flow  

❌ Not in MVP1: Graph API error handling (simulated only)  
❌ Not in MVP1: Actual Microsoft Graph calls (simulated)  
❌ Not in MVP1: Web dashboard  

### Production Readiness

**Before production use:**
1. Implement actual Graph API calls (currently simulated)
2. Add error handling for Graph API failures
3. Set up monitoring and alerting
4. Establish backup/recovery procedures
5. Train users on approval workflow

---

## License

Internal use only. Contact your IT team for support.

---

## Questions?

Refer to:
- **[docs/SPEC.md](docs/SPEC.md)** — Technical specification
- **[docs/PLAN.md](docs/PLAN.md)** — Implementation plan
- **[docs/AZURE_SETUP.md](docs/AZURE_SETUP.md)** — Azure configuration guide
- **[docs/HANDOFF.md](docs/HANDOFF.md)** — MVP1 handoff document
- **~/.ms365-ai/actions.log** — Audit trail
