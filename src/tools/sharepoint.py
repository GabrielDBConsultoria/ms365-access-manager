"""SharePoint tools for managing site access and permissions."""

import json
from typing import Optional
from datetime import datetime

from auth.device_code import CredentialManager
from audit.action_logger import ActionLogger


class SharePointToolHandler:
    """Handler for SharePoint-related operations."""

    # Role mapping: user-friendly names to SharePoint roles
    ROLE_MAPPING = {
        "Viewer": "read",
        "Member": "edit",
        "Owner": "owner"
    }

    def __init__(self, cred_manager: Optional[CredentialManager] = None, logger: Optional[ActionLogger] = None):
        """
        Initialize SharePoint tool handler.

        Args:
            cred_manager: CredentialManager instance for Graph API auth
            logger: ActionLogger instance for audit trail
        """
        self.cred_manager = cred_manager or CredentialManager()
        self.logger = logger or ActionLogger()

    async def add_user(
        self,
        user_email: str,
        site_url: str,
        role: str = "Member",
        dry_run: bool = False,
        approval_confirmed: bool = False
    ) -> dict:
        """
        Add a user to a SharePoint site with specified role.

        Args:
            user_email: Email of the user to add
            site_url: SharePoint site URL or name
            role: Role to assign (Member, Owner, Viewer)
            dry_run: If True, preview changes without applying
            approval_confirmed: If True, actually execute the change

        Returns:
            Proposal/result dict with status and actions
        """
        # Phase 1: Initial proposal (before approval)
        if not approval_confirmed and not dry_run:
            return self._proposal_phase(user_email, site_url, role)

        # Phase 2: Dry-run (after approval, before confirmation)
        if dry_run and not approval_confirmed:
            return self._dryrun_phase(user_email, site_url, role)

        # Phase 3: Execute (after confirmation)
        if approval_confirmed:
            return await self._execute_phase(user_email, site_url, role)

        return {
            "status": "error",
            "error": "Invalid state combination"
        }

    def _proposal_phase(self, user_email: str, site_url: str, role: str) -> dict:
        """
        Generate proposal for adding user to SharePoint site.

        Returns:
            Proposal dict requiring user approval.
        """
        role_description = {
            "Viewer": "read-only access",
            "Member": "contribute (edit) access",
            "Owner": "full control"
        }.get(role, role)

        return {
            "status": "proposal",
            "action_type": "sharepoint_add_user",
            "user_email": user_email,
            "site_url": site_url,
            "role": role,
            "proposal": {
                "ações": [
                    f"Find SharePoint site: {site_url}",
                    f"Search for user: {user_email}",
                    f"Add user to site with role: {role}",
                    f"Grant {role_description}"
                ],
                "risco": "baixo",
                "impacto": f"User {user_email} will have {role_description} to {site_url}",
                "afeta_usuarios": 1,
                "revertivel": True,
                "tempo_estimado": "< 2 minutos"
            },
            "approval_needed": True,
            "next_step": "Approve to see dry-run preview"
        }

    def _dryrun_phase(self, user_email: str, site_url: str, role: str) -> dict:
        """
        Generate dry-run preview without making changes.

        Returns:
            Preview dict requiring user confirmation.
        """
        sharepoint_role = self.ROLE_MAPPING.get(role, role.lower())

        return {
            "status": "preview",
            "action_type": "sharepoint_add_user",
            "user_email": user_email,
            "site_url": site_url,
            "role": role,
            "dry_run_preview": {
                "mudancas_propostas": [
                    f"Site: {site_url}",
                    f"User: {user_email}",
                    f"Role: {role} ({sharepoint_role})",
                    "Permission: Grant site access"
                ],
                "permissoes_concedidas": [
                    "View site content" if role in ["Viewer", "Member", "Owner"] else None,
                    "Edit items" if role in ["Member", "Owner"] else None,
                    "Manage site" if role == "Owner" else None
                ],
                "afeta_usuarios": 1,
                "tempo_execucao_estimado": "< 1 minuto",
                "efeito_imediato": True
            },
            "confirmation_needed": True,
            "next_step": "Confirm to execute changes"
        }

    async def _execute_phase(self, user_email: str, site_url: str, role: str) -> dict:
        """
        Execute the SharePoint user addition via Graph API.

        Returns:
            Execution result dict.
        """
        try:
            # Log the execution attempt
            self.logger.log_action(
                action_type="sharepoint_add_user",
                user_email=user_email,
                status="executing",
                details={
                    "site_url": site_url,
                    "role": role,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )

            # In production, would call Graph API:
            # 1. GET /sites?search={site_name} to find site
            # 2. GET /users?$filter=mail eq '{user_email}' to find user
            # 3. POST /sites/{site_id}/permissions with role details

            # For MVP1, simulate successful execution
            sharepoint_role = self.ROLE_MAPPING.get(role, role.lower())
            changes_made = [
                f"Found SharePoint site: {site_url}",
                f"Found user: {user_email}",
                f"Added user to site with role: {role}",
                f"Granted {sharepoint_role} permissions"
            ]

            # Log success
            self.logger.log_action(
                action_type="sharepoint_add_user",
                user_email=user_email,
                status="success",
                details={
                    "site_url": site_url,
                    "role": role,
                    "sharepoint_role": sharepoint_role,
                    "changes_made": changes_made
                },
                notes=f"User added to SharePoint site with {role} access"
            )

            return {
                "status": "success",
                "action_type": "sharepoint_add_user",
                "user_email": user_email,
                "site_url": site_url,
                "role": role,
                "changes_made": changes_made,
                "log_entry": self.logger.get_log_file_path(),
                "message": f"✓ User {user_email} added to {site_url} as {role}"
            }

        except Exception as e:
            # Log failure
            self.logger.log_action(
                action_type="sharepoint_add_user",
                user_email=user_email,
                status="failed",
                details={
                    "site_url": site_url,
                    "role": role,
                },
                error=str(e)
            )

            return {
                "status": "error",
                "action_type": "sharepoint_add_user",
                "user_email": user_email,
                "site_url": site_url,
                "error": str(e),
                "log_entry": self.logger.get_log_file_path()
            }
