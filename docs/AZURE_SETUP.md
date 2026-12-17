# Microsoft 365 / Azure Setup Documentation

## Tenant Information

**Tenant ID:** _(provide)_  
**Admin Email:** _(provide — see "Required Role" below, Global Admin is not required)_

---

## Required Role (not Global Admin)

The local simulations do not require a tenant role to apply a change, because they do not apply changes. For a future live integration, start with the operation-specific administrative roles below. These are candidates to verify against the exact endpoint and resource, not a validated permission matrix. Do not assign Global Administrator just to run this tool.

| Tool | Candidate Microsoft Entra role for a live integration |
|------|-------------------------------|
| `teams_enable_external_guests` | **Teams Administrator** |
| `sharepoint_add_user` | **SharePoint Administrator** (or **Groups Administrator**, if the target site is backed by a Microsoft 365 Group) |

Role references: [SharePoint Administrator](https://learn.microsoft.com/sharepoint/sharepoint-admin-role) and [Teams Administrator](https://learn.microsoft.com/entra/identity/role-based-access-control/permissions-reference#teams-administrator). For a group-backed site, verify whether the intended operation is membership in the Microsoft 365 group or a direct SharePoint grant; the two are not interchangeable.

---

## Graph permissions for a future live integration

The MVP1 Teams and SharePoint execution paths are simulated. They do not establish which Graph permissions are necessary or sufficient. For each live operation, document the supported endpoint or admin interface, delegated scopes and consent (if using Graph), operator role, and any tenant policy prerequisites. An Entra role does not itself grant delegated Graph permissions to the client. See [Microsoft Graph permissions](https://learn.microsoft.com/en-us/graph/permissions-overview).

---

## Device Code Flow Authentication

1. When a code path requests a token through `DeviceCodeCredential`, the client displays a verification URL and a short-lived user code.
2. Open the displayed URL yourself, enter the code, and sign in to the intended tenant. Complete any applicable verification or consent prompts.
3. The client polls the Microsoft identity platform for the token. There is no redirect to a localhost callback.
4. Token acquisition confirms authentication only. It does not prove that a particular Microsoft 365 operation is permitted or that any change was applied.

See [Microsoft identity platform: Device Code Flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-device-code).

---

## Testing Auth

Run this as a local import/setup check only. A passing result does not prove sign-in, token acquisition, or tenant writes:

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

## Client configuration

The credential code supplies a client ID. Device Code Flow does not use a localhost redirect or a client secret, but it still authenticates through an application identity. For future live use, verify that the selected client application, requested scopes, required consent, and tenant policies allow the intended operation. Do not grant broad scopes based on this guide alone.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No browser opens | Open the verification URL printed by the client. If there is no code, confirm this code path actually requests a token. |
| Device code expires | Start a new token request and use the newly issued code. |
| "Permission denied" from a live API | Verify the tenant, endpoint, operator role, delegated scopes, consent, and applicable tenant policy. Do not assume a broader role fixes a missing scope. |
| "Credential not found" | Restart Python. Cache may be stale. |

