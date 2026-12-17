# MS365 Access Manager - MVP1 Handoff Document

**Date:** 2026-12-16  
**Status:** Local prototype with simulated Teams and SharePoint execution. Not approved for production writes.

## What was built

The local MCP server registers two tools in Claude, demonstrates the proposal → approval → preview → confirmation workflow, and records simulated results in a local JSONL log. A separate module prepares a Device Code Flow credential. Initializing that credential is not proof of token acquisition, delegated permissions, or a successful tenant operation.

## Validation status

| Tool | Local behavior covered | Effective change in a live tenant | Role used for live validation |
|---|---|---|---|
| `teams_enable_external_guests` | Proposal, preview, confirmation, and simulated execution | Not validated by this repository. A simulated success is not a policy change. | Not recorded; Teams Administrator is a candidate to verify. |
| `sharepoint_add_user` | Same simulated workflow with Viewer, Member, and Owner choices | Not validated by this repository. A simulated success is not a grant of site access. | Not recorded; verify the candidate role for the exact operation and site type. |

An invitation sent to an external attendee is evidence of the send, not of successful entry, a policy change by this MCP, or SharePoint access. Keep real invitation outcomes separate from this matrix unless the exact tool revision, operation, operator role, and effective result can be tied to an approved live validation. Keep client names, account details, tenant identifiers, and raw logs out of this public repository.

## Local verification

Follow the [README](../README.md) to run the server and the local tests:

```bash
python -m pytest tests/ -v
```

The workflow tests exercise the server, approvals, previews, simulated results, and logging. They do not demonstrate live Microsoft Graph writes. See the [setup guide](AZURE_SETUP.md#device-code-flow-authentication) for what the authentication check does and does not establish.

The local log at `~/.ms365-ai/actions.log` may contain operator and target emails, site names, and role details. Treat it as internal. A success entry from the simulated tools is not proof of an effective access change.

## Operational limits

- One configured tenant and one operation at a time; no scheduling or batching.
- No built-in undo. Any future live integration needs a documented reversal procedure.
- The audit log is local. It is not a substitute for the tenant’s own audit records.

## Repository entry points

| File | Purpose |
|---|---|
| [`main.py`](../main.py) and [`src/server.py`](../src/server.py) | Local entry point and MCP tool routing |
| [`src/tools/teams.py`](../src/tools/teams.py) and [`src/tools/sharepoint.py`](../src/tools/sharepoint.py) | Simulated execution paths |
| [`src/auth/device_code.py`](../src/auth/device_code.py) | Credential setup |
| [`src/audit/action_logger.py`](../src/audit/action_logger.py) | Local JSONL logging |

## Before live use

1. Identify and implement the supported API or administration interface for each operation. Document the required scopes, tenant policies, and least-privileged operator role.
2. With owner approval, validate in a test tenant. For Teams, read back the effective organizer policy and verify guest entry in a controlled meeting. For SharePoint, read back the granted role and verify access as the intended test user.
3. Verify a denied operation and a reversal procedure. Record date, revision, tool, test environment, role, result, and a reference to the private evidence. Keep each tool pending until its own validation is complete.

## References

- [README](../README.md): usage, limitations, and production readiness
- [Azure setup](AZURE_SETUP.md): Device Code Flow and live-permission considerations
- [Technical specification](SPEC.md) and [implementation plan](PLAN.md): design intent, not proof of live validation
- [Local verification script](../final_verification.py): prototype checks
