# Microsoft 365 / Azure Setup Documentation

## Tenant Information

**Tenant ID:** _(provide)_  
**Global Admin Email:** _(provide)_

---

## Graph API Permissions Required

### For Teams Tool (`teams_enable_external_guests`)
- `Team.ReadWrite.All` — Modify Teams meeting policies

### For SharePoint Tool (`sharepoint_add_user`)
- `Sites.ReadWrite.All` — Read and write to SharePoint sites
- `User.Read.All` — Read user information across the organization

### General
- `User.Read` — Basic user information

---

## Device Code Flow Authentication

### How it works:
1. When the tool first runs, it uses `DeviceCodeCredential` from `azure-identity`
2. Browser opens automatically with an Azure AD login screen
3. You authenticate with your global admin account
4. Browser redirects back to localhost with an auth token
5. Token is used for the session, then discarded

### Key points:
- **No hardcoded secrets** — secure by design
- **Ephemeral** — new login per session (or short cache)
- **User-controlled** — you approve the login, not an automated service account

---

## Testing Auth

Run this to verify imports work:

```bash
cd ms365-access-manager
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python test_auth.py
```

Expected output:
```
✓ Azure Identity imports OK
✓ MsgGraph imports OK
✓ MCP imports OK
Ready for Phase 1
```

---

## Permission Setup (If Needed)

If you need to grant these permissions to a service principal or app registration:

1. Go to Azure Portal → App Registrations → Your App
2. API Permissions → Add a permission
3. Search for "Microsoft Graph"
4. Add the permissions listed above
5. Grant admin consent

**For this MVP1:** You are using your personal global admin account, so permissions are automatic.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Browser doesn't open | Check firewall. Ensure localhost:8000 is accessible. |
| Auth times out | Device code flow has ~10 min window. Try again. |
| "Permission denied" from Graph API | Ensure global admin account is being used. |
| "Credential not found" | Restart Python. Cache may be stale. |

