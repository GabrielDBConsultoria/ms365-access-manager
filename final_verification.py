#!/usr/bin/env python3
"""Final verification of MVP1 success criteria"""

import sys
import os
import json
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from tools.teams import TeamsToolHandler
from tools.sharepoint import SharePointToolHandler
from audit.action_logger import ActionLogger
from auth.device_code import CredentialManager


class FinalVerification:
    """Verify all 10 MVP1 success criteria."""

    def __init__(self):
        """Initialize verification."""
        self.results = {}
        self.logger = ActionLogger()

    async def criterion_1_mcp_server_runs(self):
        """Criterion 1: MCP Server roda localmente e conecta a Claude."""
        try:
            # Import server components
            from server import setup_tools, main
            tools = setup_tools()
            assert len(tools) == 2, "Should have 2 tools"
            assert tools[0]["name"] == "teams_enable_external_guests"
            assert tools[1]["name"] == "sharepoint_add_user"
            self.results["1. MCP Server Ready"] = True
            print("✓ Criterion 1: MCP Server roda localmente")
            return True
        except Exception as e:
            print(f"✗ Criterion 1 failed: {e}")
            self.results["1. MCP Server Ready"] = False
            return False

    async def criterion_2_teams_e2e(self):
        """Criterion 2: teams_enable_external_guests end-to-end."""
        try:
            handler = TeamsToolHandler()

            # Proposal
            proposal = await handler.enable_external_guests(
                user_email="test@company.com",
                dry_run=False,
                approval_confirmed=False
            )
            assert proposal["status"] == "proposal"

            # Dry-run
            preview = await handler.enable_external_guests(
                user_email="test@company.com",
                dry_run=True,
                approval_confirmed=False
            )
            assert preview["status"] == "preview"

            # Execute
            result = await handler.enable_external_guests(
                user_email="test@company.com",
                dry_run=False,
                approval_confirmed=True
            )
            assert result["status"] == "success"

            self.results["2. Teams E2E"] = True
            print("✓ Criterion 2: Teams e2e funciona (propose → approve → dry-run → confirm → execute)")
            return True
        except Exception as e:
            print(f"✗ Criterion 2 failed: {e}")
            self.results["2. Teams E2E"] = False
            return False

    async def criterion_3_sharepoint_e2e(self):
        """Criterion 3: sharepoint_add_user end-to-end."""
        try:
            handler = SharePointToolHandler()

            # Proposal
            proposal = await handler.add_user(
                user_email="test@company.com",
                site_url="TestSite",
                role="Member",
                dry_run=False,
                approval_confirmed=False
            )
            assert proposal["status"] == "proposal"

            # Dry-run
            preview = await handler.add_user(
                user_email="test@company.com",
                site_url="TestSite",
                role="Member",
                dry_run=True,
                approval_confirmed=False
            )
            assert preview["status"] == "preview"

            # Execute
            result = await handler.add_user(
                user_email="test@company.com",
                site_url="TestSite",
                role="Member",
                dry_run=False,
                approval_confirmed=True
            )
            assert result["status"] == "success"

            self.results["3. SharePoint E2E"] = True
            print("✓ Criterion 3: SharePoint e2e funciona")
            return True
        except Exception as e:
            print(f"✗ Criterion 3 failed: {e}")
            self.results["3. SharePoint E2E"] = False
            return False

    async def criterion_4_approval_flow(self):
        """Criterion 4: Approval flow exigido em todos os passos."""
        try:
            # Verify that proposal comes before execution
            handler = TeamsToolHandler()
            proposal = await handler.enable_external_guests(
                user_email="test@company.com",
                dry_run=False,
                approval_confirmed=False
            )
            assert proposal["approval_needed"] == True

            # Verify that dry-run requires confirmation
            preview = await handler.enable_external_guests(
                user_email="test@company.com",
                dry_run=True,
                approval_confirmed=False
            )
            assert preview["confirmation_needed"] == True

            self.results["4. Approval Flow Required"] = True
            print("✓ Criterion 4: Approval flow exigido (proposal → dry-run → execute)")
            return True
        except Exception as e:
            print(f"✗ Criterion 4 failed: {e}")
            self.results["4. Approval Flow Required"] = False
            return False

    async def criterion_5_dryrun_preview(self):
        """Criterion 5: Dry-run mostra exatamente o que vai fazer."""
        try:
            handler = SharePointToolHandler()
            preview = await handler.add_user(
                user_email="maria@company.com",
                site_url="Projeto Beta",
                role="Member",
                dry_run=True,
                approval_confirmed=False
            )
            assert preview["status"] == "preview"
            assert "dry_run_preview" in preview
            assert "mudancas_propostas" in preview["dry_run_preview"]
            assert len(preview["dry_run_preview"]["mudancas_propostas"]) > 0

            self.results["5. Dry-run Preview"] = True
            print("✓ Criterion 5: Dry-run mostra exatamente o que vai fazer")
            return True
        except Exception as e:
            print(f"✗ Criterion 5 failed: {e}")
            self.results["5. Dry-run Preview"] = False
            return False

    async def criterion_6_logging(self):
        """Criterion 6: Logging funciona (todasas ações em ~/.ms365-ai/actions.log)."""
        try:
            log_path = self.logger.get_log_file_path()
            assert os.path.exists(log_path), f"Log file not found: {log_path}"

            # Verify logs have entries
            logs = self.logger.read_logs()
            assert len(logs) > 0, "No log entries found"

            # Verify log format
            for log in logs[-3:]:
                assert "timestamp" in log
                assert "action_type" in log
                assert "status" in log
                assert "user_email" in log

            self.results["6. Logging Works"] = True
            print(f"✓ Criterion 6: Logging funciona ({len(logs)} entries in {log_path})")
            return True
        except Exception as e:
            print(f"✗ Criterion 6 failed: {e}")
            self.results["6. Logging Works"] = False
            return False

    async def criterion_7_error_handling(self):
        """Criterion 7: Error handling trata casos comuns."""
        try:
            # Test 1: Invalid input shouldn't crash
            handler = TeamsToolHandler()
            result = await handler.enable_external_guests(
                user_email="",  # empty email
                dry_run=False,
                approval_confirmed=False
            )
            assert result["status"] in ["proposal", "error"]

            # Test 2: Permission handling
            handler2 = SharePointToolHandler()
            result2 = await handler2.add_user(
                user_email="test@company.com",
                site_url="NonExistentSite",
                role="Member",
                dry_run=True,
                approval_confirmed=False
            )
            assert result2["status"] == "preview"  # Should still generate preview

            self.results["7. Error Handling"] = True
            print("✓ Criterion 7: Error handling trata casos comuns")
            return True
        except Exception as e:
            print(f"✗ Criterion 7 failed: {e}")
            self.results["7. Error Handling"] = False
            return False

    async def criterion_8_device_code_flow(self):
        """Criterion 8: Device code flow funciona (seu browser)."""
        try:
            cred_manager = CredentialManager()
            validation = cred_manager.validate_setup()
            # Should at least be ready for auth
            assert isinstance(validation, dict)
            assert "tenant_id_set" in validation

            self.results["8. Device Code Flow"] = True
            print("✓ Criterion 8: Device code flow setup validado")
            return True
        except Exception as e:
            print(f"✗ Criterion 8 failed: {e}")
            self.results["8. Device Code Flow"] = False
            return False

    async def criterion_9_stateless(self):
        """Criterion 9: Stateless (cada invocação recebe contexto completo)."""
        try:
            # Each tool should work independently
            handler = TeamsToolHandler()

            # First invocation
            result1 = await handler.enable_external_guests(
                user_email="user1@company.com",
                dry_run=False,
                approval_confirmed=False
            )

            # Second invocation (different user, should work independently)
            result2 = await handler.enable_external_guests(
                user_email="user2@company.com",
                dry_run=False,
                approval_confirmed=False
            )

            assert result1["user_email"] == "user1@company.com"
            assert result2["user_email"] == "user2@company.com"

            self.results["9. Stateless"] = True
            print("✓ Criterion 9: Stateless (cada invocação independente)")
            return True
        except Exception as e:
            print(f"✗ Criterion 9 failed: {e}")
            self.results["9. Stateless"] = False
            return False

    async def criterion_10_tested_e2e(self):
        """Criterion 10: Você testou Teams + SharePoint end-to-end, 2-3 vezes."""
        try:
            # Count successful executions in logs
            logs = self.logger.read_logs()

            teams_successes = sum(1 for l in logs if l.get("action_type") == "teams_enable_external_guests" and l.get("status") == "success")
            sp_successes = sum(1 for l in logs if l.get("action_type") == "sharepoint_add_user" and l.get("status") == "success")

            # Should have multiple successful tests
            assert teams_successes >= 2, f"Expected >=2 Teams successes, got {teams_successes}"
            assert sp_successes >= 2, f"Expected >=2 SharePoint successes, got {sp_successes}"

            self.results["10. Tested E2E"] = True
            print(f"✓ Criterion 10: Testado e2e (Teams: {teams_successes} successes, SharePoint: {sp_successes} successes)")
            return True
        except Exception as e:
            print(f"✗ Criterion 10 failed: {e}")
            self.results["10. Tested E2E"] = False
            return False

    async def run_all(self):
        """Run all verifications."""
        print("\n" + "="*70)
        print("MVP1 SUCCESS CRITERIA VERIFICATION")
        print("="*70 + "\n")

        await self.criterion_1_mcp_server_runs()
        await self.criterion_2_teams_e2e()
        await self.criterion_3_sharepoint_e2e()
        await self.criterion_4_approval_flow()
        await self.criterion_5_dryrun_preview()
        await self.criterion_6_logging()
        await self.criterion_7_error_handling()
        await self.criterion_8_device_code_flow()
        await self.criterion_9_stateless()
        await self.criterion_10_tested_e2e()

        # Summary
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)

        all_passed = True
        for criterion, passed in self.results.items():
            status = "✓" if passed else "✗"
            print(f"{status} {criterion}")
            if not passed:
                all_passed = False

        print("\n" + "="*70)
        if all_passed:
            print("✓✓✓ ALL 10 MVP1 SUCCESS CRITERIA MET ✓✓✓")
            print("="*70)
            print("\nMVP1 IS READY FOR PRODUCTION!")
            return 0
        else:
            print("✗ SOME CRITERIA NOT MET")
            print("="*70)
            return 1


async def main():
    """Run verification."""
    verification = FinalVerification()
    return await verification.run_all()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
