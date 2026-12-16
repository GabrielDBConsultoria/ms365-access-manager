"""Data types for MS365 Access Manager"""

from dataclasses import dataclass
from typing import Optional, List, Literal


@dataclass
class Proposal:
    """Structured proposal for an action."""
    ações: List[str]  # List of actions to be taken
    risco: Literal["baixo", "médio", "alto"]  # Risk level
    impacto: str  # Impact description
    estebado_por: Optional[str] = None  # Backed by (e.g., policy name)


@dataclass
class ActionRequest:
    """Request to perform an action."""
    action_type: str
    user_email: str
    target_email_or_site: str
    parameters: dict


@dataclass
class ActionProposal:
    """Proposal response from tool."""
    status: Literal["proposal", "preview", "executed", "rejected", "error"]
    action_type: str
    proposal: Proposal
    approval_needed: bool
    confirmation_needed: bool = False
    error: Optional[str] = None


@dataclass
class DryRunPreview:
    """Preview of what would happen in dry-run mode."""
    status: str
    action_type: str
    dry_run_preview: str
    confirmation_needed: bool
    changes: List[str]


@dataclass
class ExecutionResult:
    """Result of executing an action."""
    status: Literal["success", "failed", "partial"]
    action_type: str
    changes_made: List[str]
    error: Optional[str] = None
    log_entry_id: Optional[str] = None
