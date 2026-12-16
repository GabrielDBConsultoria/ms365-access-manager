# MS365 Access Manager — Execution Plan

**Timeline:** MVP1 em 1-2 semanas  
**Method:** Sequential tasks, one per context (no parallel, full focus)

---

## Phase 0: Setup & Exploration (Day 1)

### Task 0.1: Repository & Environment Setup
**Goal:** Prepare local environment  
**Work:**
- Create project directory: `D:\Projetos\vscode\ms365-access-manager\`
- Create `.env` for secrets (not committed)
- Create `requirements.txt` with dependencies:
  - `mcp` (Python MCP SDK)
  - `msgraph-core` (Microsoft Graph)
  - `azure-identity` (Device code flow auth)
  - `click` (CLI framework)
  - `python-dotenv` (env vars)
- Create `.gitignore` (logs, .env, `__pycache__`, venv)
- Initialize git repo (or note: not a git repo yet)

**Deliverable:** Environment ready, all deps installable

**Estimate:** 30 min

---

### Task 0.2: Microsoft Azure Setup
**Goal:** Create service principal context (even though using device code, need to understand tenant setup)  
**Work:**
- Document your tenant ID
- Document your global admin user (you)
- Verify Graph API permissions needed:
  - `Team.ReadWrite.All` (Teams)
  - `Sites.ReadWrite.All` (SharePoint)
  - `User.Read` (basic user info)
- Create a simple test: `python -c "from azure.identity import DeviceCodeCredential; print('OK')"`

**Deliverable:** Tenant context documented, auth imports working

**Estimate:** 30 min

---

## Phase 1: MCP Server Foundation (Days 1-2)

### Task 1.1: MCP Server Scaffold
**Goal:** Create basic MCP server that accepts connections  
**Work:**
```
src/
  __init__.py
  server.py          # MCP server main
  tools/
    __init__.py
    teams.py         # Teams tools (teams_enable_external_guests)
    sharepoint.py    # SharePoint tools (sharepoint_add_user, etc)
  auth/
    __init__.py
    device_code.py   # Device code flow
  logging/
    __init__.py
    action_logger.py # JSON logging to ~/.ms365-ai/actions.log
  models/
    __init__.py
    types.py         # Request/response types

main.py              # Entry point
```

**Code:**
- `server.py`: Initialize MCP server with standard protocol
- `main.py`: Start server with `python main.py` (listens on stdio for Claude)

**Deliverable:** MCP server starts and responds to basic protocol handshake

**Test:** Manual MCP client connects, server responds

**Estimate:** 2 hours

---

### Task 1.2: Device Code Flow Auth
**Goal:** Implement secure authentication  
**Work:**
- Implement `DeviceCodeCredential` from `azure-identity`
- Credential caches briefly (session-scoped)
- Error handling: auth failure, timeout, denied
- Document: "On first run, browser opens. Login with your account. Code appears in CLI."

**Deliverable:** `CredentialManager` class that:
- Gets device code
- Opens browser for login
- Returns authenticated Graph client
- Handles errors

**Test:** Run `python test_auth.py`, browser opens, you login, graph client ready

**Estimate:** 1.5 hours

---

## Phase 2: Teams Tool Implementation (Days 2-3)

### Task 2.1: `teams_enable_external_guests` Tool
**Goal:** Implement Teams meeting policy modification  
**Work:**

**Step 1: Understand Teams Graph API**
- Research: GET `/teams/policies/meeting`
- Research: PATCH `/teams/policies/meeting` to modify
- Document: Which policy fields control external guests (search "external guest access" in Teams Graph docs)

**Step 2: Implement tool**
```python
async def teams_enable_external_guests(
    user_email: str,
    meeting_policy: str = "default",
    dry_run: bool = False
) -> dict:
    """Enable external guests in Teams for a user."""
    # 1. Validate user exists
    # 2. Get current policy
    # 3. Build proposal (structured format)
    # 4. If dry_run: return preview only
    # 5. If not dry_run: apply policy via Graph API
    # 6. Log action
```

**Step 3: Register tool with MCP**
- Add tool definition to MCP server
- Tool input schema matches spec (user_email, meeting_policy, dry_run)
- Tool output matches proposal format

**Deliverable:**
- Tool invokable from MCP
- Proposal format returned
- Graph API calls logged

**Test:** Invoke from Claude chat, see proposal, approve (not execute yet)

**Estimate:** 3 hours

---

### Task 2.2: Approval Flow for Teams
**Goal:** Implement 4-step approval process (propose → approve → dry-run → confirm → execute)  
**Work:**

This is handled **by Claude itself**, not the tool. Here's the pattern:

1. **User says:** "Habilite external guests pra João"
2. **Claude calls tool** with `dry_run=false` (but tool returns proposal, not execute)
3. **Tool returns:** `{ proposal: {...}, approval_needed: true }`
4. **Claude sees** approval_needed=true, **asks user:** "Ações: [...] | Risco: baixo | Aprova?"
5. **User says:** "Aprova"
6. **Claude calls tool again** with `dry_run=true`
7. **Tool returns:** `{ dry_run_preview: "Will modify...", confirmation_needed: true }`
8. **Claude asks:** "Vou fazer X. Confirma?"
9. **User says:** "Confirma"
10. **Claude calls tool** with `dry_run=false` **for real**
11. **Tool executes** via Graph API, returns success

**Work to do:**
- Document this flow in tool description (Claude will follow it)
- Implement tool so it respects `dry_run` flag:
  - `dry_run=true`: return preview (no actual change)
  - `dry_run=false`: execute real Graph API call
- Handle state: user rejection → abort gracefully

**Deliverable:** End-to-end flow works (you can say no, Claude respects it)

**Test:** Walk through full flow 2-3 times. Approve one, reject one, confirm one.

**Estimate:** 1.5 hours

---

### Task 2.3: Logging for Teams
**Goal:** Ensure every Teams action is logged  
**Work:**
- After every execution (success/failure), write to `~/.ms365-ai/actions.log`
- Format: JSONL (one JSON per line)
- Include: timestamp, action_type, user, status, graph_api_calls, result, notes

**Deliverable:** `~/.ms365-ai/actions.log` has Teams entries after execution

**Test:** Execute Teams action, check log file exists and contains action

**Estimate:** 1 hour

---

## Phase 3: SharePoint Tool Implementation (Days 3-4)

### Task 3.1: `sharepoint_add_user` Tool
**Goal:** Implement SharePoint site access management  
**Work:**

**Step 1: Understand SharePoint Graph API**
- Research: GET `/sites?search={site_name}` (find site)
- Research: POST `/sites/{site_id}/permissions` (add user)
- Research: roles (Member = Contribute, Owner = Owner, Viewer = Read)

**Step 2: Implement tool**
```python
async def sharepoint_add_user(
    user_email: str,
    site_url: str,  # or site name, we search for it
    role: str = "Member",  # Member, Owner, Viewer
    dry_run: bool = False
) -> dict:
    """Add user to SharePoint site with specified role."""
    # 1. Find site by URL/name
    # 2. Find user by email
    # 3. Determine role (Member=Contribute, etc)
    # 4. Build proposal
    # 5. If dry_run: preview only
    # 6. If not dry_run: add user via Graph API
    # 7. Log
```

**Step 3: Register tool with MCP**
- Tool input: user_email, site_url, role, dry_run
- Tool output: proposal format (same as Teams)

**Deliverable:** Tool invokable, proposal returned

**Test:** Invoke from Claude, see proposal

**Estimate:** 3 hours

---

### Task 3.2: Approval Flow for SharePoint
**Goal:** Same 4-step flow as Teams  
**Work:**
- Same pattern as Task 2.2
- Respect `dry_run` flag
- Handle rejections

**Deliverable:** End-to-end approval flow works

**Test:** Walk through 2-3 times (approve, reject, confirm)

**Estimate:** 1.5 hours

---

### Task 3.3: Logging for SharePoint
**Goal:** Log all SharePoint actions  
**Work:**
- Same as Task 2.3 (action_logger already built)
- Just call it from sharepoint tool

**Deliverable:** `~/.ms365-ai/actions.log` has SharePoint entries

**Test:** Execute SharePoint action, check log

**Estimate:** 30 min

---

## Phase 4: Integration & Testing (Days 4-5)

### Task 4.1: End-to-End Test: Teams
**Goal:** Real Teams configuration from your tenant  
**Work:**
- Pick a real user (you or test user)
- Ask Claude: "Habilite reuniões externas pra [user]"
- Walk through full 4-step approval
- Verify Teams settings actually changed in Microsoft 365 admin center
- Verify log entry exists

**Deliverable:** Proof of execution (screenshot of Teams settings changed, log entry)

**Estimate:** 1 hour

---

### Task 4.2: End-to-End Test: SharePoint
**Goal:** Real SharePoint acesso from your tenant  
**Work:**
- Pick a real user (not yourself, ideally a test user)
- Pick a real SharePoint site
- Ask Claude: "Adicione [user] ao site [site] como Member"
- Walk through full 4-step approval
- Verify SharePoint permissions actually changed (check site members)
- Verify log entry exists

**Deliverable:** Proof of execution (screenshot of SharePoint members list, log entry)

**Estimate:** 1 hour

---

### Task 4.3: Error Handling Tests
**Goal:** Ensure errors don't break things  
**Work:**
- Test auth failure (revoke device code, see error message)
- Test user not found (ask for non-existent email, see error)
- Test site not found (ask for non-existent site, see error)
- Test permission denied (if applicable)

**Deliverable:** All error cases handled gracefully (tool returns error, doesn't crash)

**Estimate:** 1.5 hours

---

### Task 4.4: Logging Verification
**Goal:** Ensure all logs are complete and correct  
**Work:**
- Review `~/.ms365-ai/actions.log`
- Check all tests logged (success + failures)
- Verify log format is valid JSONL
- Verify no sensitive data in logs (no tokens, passwords)

**Deliverable:** Log file audit complete

**Estimate:** 30 min

---

## Phase 5: Documentation & Handoff (Day 5)

### Task 5.1: User Documentation
**Goal:** You can run this independently  
**Work:**
- Document: "How to run"
  ```bash
  cd ms365-access-manager
  python -m venv venv
  source venv/bin/activate  # or venv\Scripts\activate on Windows
  pip install -r requirements.txt
  python main.py
  ```
- Document: "How to use in Claude"
  - Open Claude Pro chat
  - Mention this MCP in your settings/setup
  - Start asking questions like "Adicione maria ao site Vendas"

**Deliverable:** README.md with setup + usage

**Estimate:** 1 hour

---

### Task 5.2: Code Cleanup
**Goal:** Code is clean and maintainable  
**Work:**
- Remove debug prints
- Add docstrings (one-liners per function)
- Ensure no hardcoded secrets
- Format with black/isort

**Deliverable:** Code passes basic linting

**Estimate:** 1 hour

---

### Task 5.3: Final Verification
**Goal:** MVP1 is "done"  
**Work:**
- Checklist from SPEC.md section 11 (Success Criteria)
- Do you have all 10 items? ✅
- If any missing, fix or document as MVP2

**Deliverable:** MVP1 checklist signed off

**Estimate:** 30 min

---

## Summary

| Phase | Duration | Key Milestone |
|-------|----------|---------------|
| **Phase 0** (Setup) | 1 day | Env ready, auth tested |
| **Phase 1** (MCP Foundation) | 1-2 days | Server scaffold + device code auth |
| **Phase 2** (Teams Tool) | 1-2 days | Teams enable external guests end-to-end |
| **Phase 3** (SharePoint Tool) | 1-2 days | SharePoint add user end-to-end |
| **Phase 4** (Integration & Testing) | 1 day | Real tenant tests + error cases |
| **Phase 5** (Documentation) | 1 day | Docs + cleanup + handoff |
| **TOTAL** | **~1-2 weeks** | **MVP1 ready** |

---

## Blocking Dependencies

None. Each phase builds independently and can proceed in sequence.

---

## Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Microsoft Graph API changes | Docs are kept up-to-date. Use official SDK. |
| Auth expires | Device code flow handles refresh. If fails, user re-authenticates. |
| Partial failures (e.g., user added but role not set) | Atomic operations. If any step fails, rollback or report clearly. |
| Sensitive data in logs | Never log tokens/passwords. Only log action metadata. |
| User forgets to approve | Tool doesn't execute without explicit approval. Clear prompts. |

---

## Next Steps

1. **You review SPEC.md** — does it match your vision?
2. **You review PLAN.md** — does timeline work?
3. **You approve both** → I start **Phase 0** immediately
4. Each phase completes → next phase starts (or you pause to review)

---

## Notes for Implementation Agent

When you get this plan:

- **Follow the order strictly.** Don't skip to Phase 3 before Phase 1 is done.
- **Test after each phase.** Don't batch testing to the end.
- **Logging is critical.** Every action must be logged (success/failure).
- **Approval is non-negotiable.** Tool never executes without explicit user approval (the approval happens in Claude's conversation, not in code).
- **Keep it simple MVP1.** No fancy UI, no background jobs, no multi-tenancy. Just Teams + SharePoint add-user.
- **Device code flow means:** New login per session (or short cache). That's fine. Secure.
- **Stateless:** Each tool invocation receives full context. Don't try to maintain state between calls (Claude manages conversation state).

