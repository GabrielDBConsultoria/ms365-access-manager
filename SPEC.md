# MS365 Access Manager — Specification

**Data:** 2026-12-16  
**Status:** APPROVED for implementation  
**Timeline:** MVP1 em 1-2 semanas

---

## 1. Intent & Why

**Problem:** Global admin de tenant Microsoft 365 precisa gerenciar acessos (Teams reuniões com externos, SharePoint permissions) mas GUI Microsoft é confusa e quebrada. Solução manual é repetitiva e consome tempo.

**Solution:** Ferramenta conversacional (MCP Server) integrada em qualquer chat (Claude, ChatGPT future) que permite gerenciar acessos via linguagem natural. IA diagnostica o que fazer, propõe em formato estruturado, pede approval, faz dry-run, depois executa via Graph API.

**Value:** Reduz frustração, economiza tempo em descoberta + execução, elimina dependência da GUI.

---

## 2. Goals, Non-Goals, Anti-Goals

### Goals
- ✅ Habilitar external guests em reuniões Teams (semana 1)
- ✅ Adicionar/remover usuários em SharePoint sites (semana 1-2)
- ✅ Fluxo approval completo: propõe → aprova → dry-run → confirma → executa
- ✅ Funcionar em qualquer chat com Claude (MCP agnóstico)
- ✅ Logging local de todas as ações
- ✅ Stateless dentro da sessão (você fornece contexto)

### Non-Goals
- ❌ Criar groups ou resources (apenas gerenciar acesso existing)
- ❌ Automação em background (tudo on-demand, manual trigger)
- ❌ Multi-tenant support (apenas seu tenant)
- ❌ ChatGPT integration MVP1 (future MVP2)
- ❌ Web UI (apenas terminal/chat)

### Anti-Goals
- ❌ NUNCA executar sem approval
- ❌ NUNCA executar sem dry-run preview
- ❌ NUNCA perder dados ou acesso indevidamente
- ❌ NUNCA funcionar sem logging auditável

---

## 3. Constraints

| Constraint | Implication |
|-----------|-------------|
| Device code flow auth | Novo login a cada sessão ou cache curto. Sem tokens hardcoded. |
| Stateless | Contexto completo deve vir do user em cada invocação (ou na mesma sessão). |
| Approval always | Nunca executa sem pedir OK. |
| Reversible ops | MVP1 só operações add/remove/enable/disable, todas reversíveis. |
| Local execution | Roda no seu PC/VPS, não em cloud. |
| Local logging | `~/.ms365-ai/actions.log`, formato estruturado (JSON). |

---

## 4. Approaches Considered & Decision

| Approach | Pros | Cons | Verdict |
|----------|------|------|---------|
| **MCP Server (CHOSEN)** | Agnóstico, reutilizável, standard protocol, funciona em múltiplos clients | Setup inicial de MCP | ✅ Melhor long-term |
| CLI Tool + Python Script | Simples, direto, controle total | Isolado, não funciona em chat | ❌ Menos flexível |
| Power Automate Flow | Nativo Microsoft, visual | Complexo setup, vendor lock-in | ❌ Overkill |
| Skill Claude dedicada | Mais simples de fazer | Só funciona em Claude, não agnóstico | ❌ Menos ambição |

**Decision:** MCP Server. Permite você usar em qualquer chat, qualquer client, futuro ChatGPT/etc. Setup um pouco mais complexo, mas payoff enorme.

---

## 5. Architecture High-Level

```
┌─────────────────────────────────────────────────────────────┐
│                    Chat Client (Claude Pro)                 │
│                     (qualquer harness)                       │
└────────────────────────┬────────────────────────────────────┘
                         │ MCP Protocol (stdin/stdout)
                         │
┌────────────────────────▼────────────────────────────────────┐
│                    MCP Server (Local)                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Tool: teams_enable_external_guests                   │  │
│  │ Tool: sharepoint_add_user                            │  │
│  │ Tool: sharepoint_remove_user (MVP2)                  │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
     Python             Storage          Auth
    Runtime          ~/.ms365-ai/      Device Code
                     actions.log       Flow (Browser)
        │                │                │
     ┌──▼──────────────────▼─────────────▼──┐
     │   Microsoft Graph API (Azure AD)     │
     │   Tenant: seu Microsoft 365 tenant   │
     └──────────────────────────────────────┘
```

**Flow por operação:**

```
User → Chat: "Adicione maria@contoso.com ao site 'Vendas' como Member"
       ↓
      MCP Tool receives input
       ↓
      IA analyzes: determines action = "add-user-to-site"
       ↓
      IA proposes: "Ações: [✓ add maria@contoso.com to Vendas as Member] | Risco: baixo | Aprova?"
       ↓
User → Chat: "Aprova"
       ↓
      IA triggers dry-run: "Vou adicionar maria@contoso.com ao site 'Vendas' (URL: ...) com role 'Member'. Confirma?"
       ↓
User → Chat: "Confirma"
       ↓
      IA executes via Graph API
       ↓
      Log written to ~/.ms365-ai/actions.log
       ↓
      IA reports: "✓ Pronto. Maria adicionada ao site Vendas. Log: ~/.ms365-ai/actions.log"
```

---

## 6. MCP Tools Definition (MVP1)

### Tool 1: `teams_enable_external_guests`

**Input:**
```json
{
  "action": "enable_external_guests",
  "user_email": "joao@empresa.com",
  "meeting_policy": "default",  // ou custom policy name
  "dry_run": false
}
```

**Output (Proposal format - estruturado):**
```json
{
  "proposal": {
    "actions": [
      "Set Teams meeting policy to allow external guests",
      "Add joao@empresa.com to policy scope"
    ],
    "risk": "low",
    "estimated_duration": "30 seconds",
    "reversible": true
  },
  "approval_needed": true
}
```

**Output (After approval - Dry-run):**
```json
{
  "dry_run_preview": "Will modify Teams meeting policy for joao@empresa.com to enable external guest joins. No changes made yet.",
  "confirmation_needed": true
}
```

**Output (Execution):**
```json
{
  "status": "success",
  "executed_actions": [
    "Teams meeting policy updated",
    "joao@empresa.com policy scope: external guests enabled"
  ],
  "timestamp": "2026-12-16T14:23:45Z",
  "log_id": "action_20261216_142345_teams_001"
}
```

**Graph API calls:**
- GET `/me/`  (verify user)
- PATCH `/teams/policies/meeting` (modify policy)

---

### Tool 2: `sharepoint_add_user`

**Input:**
```json
{
  "action": "add_user_to_site",
  "user_email": "maria@contoso.com",
  "site_url": "https://empresa.sharepoint.com/sites/vendas",
  "role": "Member",  // Owner, Member, Viewer
  "dry_run": false
}
```

**Output (Proposal):**
```json
{
  "proposal": {
    "actions": [
      "Add maria@contoso.com to SharePoint site 'Vendas'",
      "Grant role: Member (read/contribute)"
    ],
    "risk": "low",
    "estimated_duration": "15 seconds",
    "reversible": true
  },
  "approval_needed": true
}
```

**Output (Execution):**
```json
{
  "status": "success",
  "user_email": "maria@contoso.com",
  "site_name": "Vendas",
  "role_assigned": "Member",
  "timestamp": "2026-12-16T14:25:10Z",
  "log_id": "action_20261216_142510_sharepoint_001"
}
```

**Graph API calls:**
- GET `/sites?search=vendas` (find site)
- POST `/sites/{id}/users` (add user)
- PATCH `/sites/{id}/permissions` (set role)

---

## 7. Approval & Execution Flow

```
┌─────────────────────────────────────────────────┐
│ Step 1: User Describes Intent (natural language)│
│ "Adicione maria@contoso.com ao site Vendas"     │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ Step 2: IA Proposes (structured format)          │
│ Ações: [✓ add user] | Risco: baixo | Aprova?   │
│                                                   │
│ ⚠️  User MUST approve. IA waits for explicit OK.│
└────────────────┬────────────────────────────────┘
                 │
     ┌───────────┴───────────┐
     │                       │
   APPROVED              REJECTED
     │                       │
     ▼                       ▼
   Continue          User: "Não, muda X"
                     IA: Voltar ao step 2
                     (propõe novo plano)
     │
┌────▼────────────────────────────────────────────┐
│ Step 3: Dry-Run (preview, NO execution yet)     │
│ "Vou adicionar maria... ao site Vendas. OK?"   │
│                                                   │
│ ⚠️  User MUST confirm. IA waits.                │
└────────────────┬────────────────────────────────┘
                 │
     ┌───────────┴───────────┐
     │                       │
  CONFIRMED              CANCELLED
     │                       │
     ▼                       ▼
   Execute          User: "Cancela"
                     IA: Abort. No changes.
     │
┌────▼────────────────────────────────────────────┐
│ Step 4: Execute (real Graph API call)           │
│ Calling Graph API...                            │
│ ✓ User added to site                            │
│ Log written to ~/.ms365-ai/actions.log         │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ Step 5: Report (success/failure)                │
│ ✓ Pronto. Maria adicionada. Log: [link]        │
└─────────────────────────────────────────────────┘
```

---

## 8. Error Handling

| Error | Scenario | Behavior |
|-------|----------|----------|
| Auth failed | Device code expired or denied | Prompt for re-auth. Abort operation. |
| User not found | Email doesn't exist in tenant | Report error, don't execute. Suggest alternatives. |
| Site not found | Typo in site URL/name | Report error. Ask for clarification. |
| Permission denied | Your account lacks permission | Report "You need X permission to do Y". Abort. |
| Graph API rate limit | Too many requests | Retry with backoff. Report to user. |
| Partial failure | 1 of 2 operations succeeded | Report which succeeded/failed. Log everything. |

**General principle:** Fail early, fail safely. Never partial-execute without user knowing.

---

## 9. Logging Format

**Location:** `~/.ms365-ai/actions.log`  
**Format:** JSONL (one JSON object per line)

**Example entry:**
```json
{
  "timestamp": "2026-12-16T14:25:10Z",
  "log_id": "action_20261216_142510_sharepoint_001",
  "action_type": "sharepoint_add_user",
  "user_email": "maria@contoso.com",
  "resource": "Vendas (site)",
  "operation": "add_user_to_site",
  "role": "Member",
  "status": "success",
  "user_approval": "approved",
  "dry_run_reviewed": true,
  "execution_duration_ms": 2340,
  "graph_api_calls": [
    {"method": "GET", "endpoint": "/sites?search=vendas", "status": 200},
    {"method": "POST", "endpoint": "/sites/{id}/permissions", "status": 201}
  ],
  "result": {
    "user_added": "maria@contoso.com",
    "site_id": "...",
    "permission_id": "..."
  },
  "notes": "User confirmed dry-run before execution."
}
```

---

## 10. Out of Scope (MVP2+)

- ❌ Create new groups/sites (only manage access to existing)
- ❌ Modify site settings beyond permissions
- ❌ Batch operations (only single operations MVP1)
- ❌ Scheduling (only on-demand)
- ❌ ChatGPT integration (future)
- ❌ Multi-tenant (single tenant only)
- ❌ Undo/rollback commands (manual only, logged)

---

## 11. Success Criteria

MVP1 is "done" when:

1. ✅ MCP Server roda localmente e conecta a Claude
2. ✅ `teams_enable_external_guests` funciona end-to-end (propose → approve → dry-run → confirm → execute)
3. ✅ `sharepoint_add_user` funciona end-to-end
4. ✅ Approval flow exigido em todos os passos
5. ✅ Dry-run mostra exatamente o que vai fazer
6. ✅ Logging funciona (todas as ações em `~/.ms365-ai/actions.log`)
7. ✅ Error handling trata casos comuns (auth, not found, permission denied)
8. ✅ Device code flow funciona (seu browser)
9. ✅ Stateless (cada invocação recebe contexto completo)
10. ✅ Você testou: Teams external guests + SharePoint add user, end-to-end, 2-3 vezes

---

## 12. Tech Stack

| Component | Choice | Why |
|-----------|--------|-----|
| Language | Python 3.11+ | Graph SDK limpo, fácil debugar, standard em IA tools |
| MCP | Python MCP SDK | Standard, agnóstico, bem documentado |
| Auth | Device code flow | Seguro, seu browser, ephemeral |
| API | Microsoft Graph | Official, complete, well-maintained |
| Storage | Local JSON log | Simples, auditável, não precisa DB |
| Running | Local PC or VPS Linux | Você controla, sem cloud vendor |

