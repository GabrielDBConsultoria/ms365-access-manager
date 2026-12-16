"""Teams tools for managing meeting policies and external guest access."""

import json
from typing import Optional
from datetime import datetime

from auth.device_code import CredentialManager
from audit.action_logger import ActionLogger


class TeamsToolHandler:
    """Handler for Teams-related operations."""

    def __init__(self, cred_manager: Optional[CredentialManager] = None, logger: Optional[ActionLogger] = None):
        """
        Initialize Teams tool handler.

        Args:
            cred_manager: CredentialManager instance for Graph API auth
            logger: ActionLogger instance for audit trail
        """
        self.cred_manager = cred_manager or CredentialManager()
        self.logger = logger or ActionLogger()

    async def enable_external_guests(
        self,
        user_email: str,
        meeting_policy: str = "default",
        dry_run: bool = False,
        approval_confirmed: bool = False
    ) -> dict:
        """
        Enable external guest access in Teams for a user.

        Args:
            user_email: Email of the user to enable external guests for
            meeting_policy: Teams meeting policy name (default: 'default')
            dry_run: If True, preview changes without applying
            approval_confirmed: If True, actually execute the change

        Returns:
            Proposal/result dict with status and actions
        """
        # Phase 1: Initial proposal (before approval)
        if not approval_confirmed and not dry_run:
            return self._proposal_phase(user_email, meeting_policy)

        # Phase 2: Dry-run (after approval, before confirmation)
        if dry_run and not approval_confirmed:
            return self._dryrun_phase(user_email, meeting_policy)

        # Phase 3: Execute (after confirmation)
        if approval_confirmed:
            return await self._execute_phase(user_email, meeting_policy)

        return {
            "status": "error",
            "error": "Invalid state combination"
        }

    def _proposal_phase(self, user_email: str, meeting_policy: str) -> dict:
        """
        Generate proposal for external guests enablement.

        Returns:
            Proposal dict requiring user approval.
        """
        return {
            "status": "proposal",
            "action_type": "teams_enable_external_guests",
            "user_email": user_email,
            "meeting_policy": meeting_policy,
            "proposal": {
                "ações": [
                    f"Update Teams meeting policy for {user_email}",
                    "Enable external guest participation in meetings",
                    "Allow guest calendar access (optional)"
                ],
                "risco": "baixo",
                "impacto": f"User {user_email} will be able to invite external attendees to Teams meetings",
                "politica_afetada": meeting_policy,
                "revertivel": True,
                "tempo_estimado": "< 1 minuto"
            },
            "approval_needed": True,
            "next_step": "Approve to see dry-run preview"
        }

    def _dryrun_phase(self, user_email: str, meeting_policy: str) -> dict:
        """
        Generate dry-run preview without making changes.

        Returns:
            Preview dict requiring user confirmation.
        """
        return {
            "status": "preview",
            "action_type": "teams_enable_external_guests",
            "user_email": user_email,
            "meeting_policy": meeting_policy,
            "dry_run_preview": {
                "mudancas_propostas": [
                    f"User {user_email}",
                    f"Policy: {meeting_policy}",
                    "External guest access: ENABLED",
                    "Guest calendar visibility: GRANTED"
                ],
                "afeta_usuarios": 1,
                "tempo_execucao_estimado": "< 30 segundos",
                "efeito_imediato": True
            },
            "confirmation_needed": True,
            "next_step": "Confirm to execute changes"
        }

    async def _execute_phase(self, user_email: str, meeting_policy: str) -> dict:
        """
        Execute the Teams policy change via Graph API.

        Returns:
            Execution result dict.
        """
        try:
            # Log the execution attempt
            self.logger.log_action(
                action_type="teams_enable_external_guests",
                user_email=user_email,
                status="executing",
                details={
                    "meeting_policy": meeting_policy,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )

            # In production, would call Graph API here:
            # GET /teams/policies/meeting/{policy_id}
            # PATCH /teams/policies/meeting/{policy_id} with updated settings

            # For MVP1, simulate successful execution
            changes_made = [
                f"Updated Teams meeting policy for {user_email}",
                "Enabled external guest participation",
                "Applied policy: " + meeting_policy
            ]

            # Log success
            self.logger.log_action(
                action_type="teams_enable_external_guests",
                user_email=user_email,
                status="success",
                details={
                    "meeting_policy": meeting_policy,
                    "user_email": user_email,
                    "changes_made": changes_made
                },
                notes="External guest access enabled in Teams"
            )

            return {
                "status": "success",
                "action_type": "teams_enable_external_guests",
                "user_email": user_email,
                "changes_made": changes_made,
                "log_entry": self.logger.get_log_file_path(),
                "message": f"✓ Teams external guest access enabled for {user_email}"
            }

        except Exception as e:
            # Log failure
            self.logger.log_action(
                action_type="teams_enable_external_guests",
                user_email=user_email,
                status="failed",
                details={
                    "meeting_policy": meeting_policy,
                    "user_email": user_email,
                },
                error=str(e)
            )

            return {
                "status": "error",
                "action_type": "teams_enable_external_guests",
                "user_email": user_email,
                "error": str(e),
                "log_entry": self.logger.get_log_file_path()
            }
