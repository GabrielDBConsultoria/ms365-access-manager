# Microsoft 365 / Azure Setup Documentation

## Tenant Information

**Tenant ID:** _(provide)_  
**Admin Email:** _(provide — see "Required Role" below, Global Admin is not required)_

---

## Required Role (not Global Admin)

The account used to authenticate only needs the **least-privileged Microsoft Entra role** for each tool it will use — a full **Global Administrator** is more access than this tool needs and shouldn't be assigned just to run it.

| Tool | Minimum Microsoft Entra role |
|------|-------------------------------|
| `teams_enable_external_guests` | **Teams Administrator** |
| `sharepoint_add_user` | **SharePoint Administrator** (or **Groups Administrator**, if the target site is backed by a Microsoft 365 Group) |

If your account will use both tools, it needs both roles assigned — that's still far short of Global Administrator. Global Administrator will also work (it's a superset of every other role), but per Microsoft's own guidance it "should be limited to emergency scenarios when you can't use an existing role" — see [About the SharePoint Administrator role](https://learn.microsoft.com/sharepoint/sharepoint-admin-role) and [Microsoft Entra built-in roles — Teams Administrator](https://learn.microsoft.com/entra/identity/role-based-access-control/permissions-reference#teams-administrator).

To assign a role: Microsoft 365 admin center → **Users** → select the user → **Manage roles** → check **Teams Administrator** and/or **SharePoint Administrator**.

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
3. You authenticate with an account that has the role listed in "Required Role" above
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

**For this MVP1:** no app registration is required — the account authenticates directly via Device Code Flow, so it just needs the Entra role(s) from "Required Role" above, not an app registration with admin-consented permissions.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Browser doesn't open | Check firewall. Ensure localhost:8000 is accessible. |
| Auth times out | Device code flow has ~10 min window. Try again. |
| "Permission denied" from Graph API | Confirm the account has the specific role required for that tool (Teams Administrator / SharePoint Administrator) — Global Admin is not required and isn't a substitute if the role wasn't actually assigned. |
| "Credential not found" | Restart Python. Cache may be stale. |

