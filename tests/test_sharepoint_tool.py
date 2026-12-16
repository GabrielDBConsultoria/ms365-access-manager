"""Test SharePoint tool implementation"""

import sys
import os
import json
import asyncio

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tools.sharepoint import SharePointToolHandler
from audit.action_logger import ActionLogger


async def test_proposal_phase():
    """Test proposal phase (before approval)."""
    handler = SharePointToolHandler()
    result = await handler.add_user(
        user_email="user@company.com",
        site_url="Sales",
        role="Member",
        dry_run=False,
        approval_confirmed=False
    )

    assert result["status"] == "proposal", f"Expected status 'proposal', got {result['status']}"
    assert result["approval_needed"] == True
    assert "ações" in result["proposal"]
    print("✓ Proposal phase works")
    return result


async def test_dryrun_phase():
    """Test dry-run phase (after approval, before confirmation)."""
    handler = SharePointToolHandler()
    result = await handler.add_user(
        user_email="user@company.com",
        site_url="Sales",
        role="Member",
        dry_run=True,
        approval_confirmed=False
    )

    assert result["status"] == "preview", f"Expected status 'preview', got {result['status']}"
    assert result["confirmation_needed"] == True
    assert "dry_run_preview" in result
    print("✓ Dry-run phase works")
    return result


async def test_execute_phase():
    """Test execution phase (after confirmation)."""
    handler = SharePointToolHandler()
    result = await handler.add_user(
        user_email="user@company.com",
        site_url="Sales",
        role="Member",
        dry_run=False,
        approval_confirmed=True
    )

    assert result["status"] == "success", f"Expected status 'success', got {result['status']}"
    assert "changes_made" in result
    print("✓ Execute phase works")
    return result


async def test_different_roles():
    """Test different role assignments."""
    handler = SharePointToolHandler()

    for role in ["Viewer", "Member", "Owner"]:
        result = await handler.add_user(
            user_email="user@company.com",
            site_url="Sales",
            role=role,
            dry_run=False,
            approval_confirmed=True
        )
        assert result["status"] == "success"
        assert result["role"] == role

    print("✓ Different roles work (Viewer, Member, Owner)")


async def test_logging():
    """Test that actions are logged."""
    logger = ActionLogger()
    handler = SharePointToolHandler(logger=logger)

    # Execute an action
    await handler.add_user(
        user_email="test@company.com",
        site_url="Sales",
        role="Member",
        dry_run=False,
        approval_confirmed=True
    )

    # Check logs
    logs = logger.read_logs(limit=1)
    assert len(logs) > 0, "No logs found"
    assert logs[-1]["action_type"] == "sharepoint_add_user"
    print("✓ Logging works")


async def test_approval_flow_sequence():
    """Test complete 4-step approval flow."""
    handler = SharePointToolHandler()

    # Step 1: Propose
    proposal = await handler.add_user(
        user_email="maria@company.com",
        site_url="Vendas",
        role="Member",
        dry_run=False,
        approval_confirmed=False
    )
    assert proposal["status"] == "proposal"
    print("  Step 1: Proposal ✓")

    # Step 2: Preview (dry-run)
    preview = await handler.add_user(
        user_email="maria@company.com",
        site_url="Vendas",
        role="Member",
        dry_run=True,
        approval_confirmed=False
    )
    assert preview["status"] == "preview"
    print("  Step 2: Preview ✓")

    # Step 3: Execute
    executed = await handler.add_user(
        user_email="maria@company.com",
        site_url="Vendas",
        role="Member",
        dry_run=False,
        approval_confirmed=True
    )
    assert executed["status"] == "success"
    print("  Step 3: Execute ✓")

    print("✓ Full approval flow works")


async def test_multiple_sites():
    """Test adding user to multiple different sites."""
    handler = SharePointToolHandler()

    sites = ["Sales", "Marketing", "HR"]
    for site in sites:
        result = await handler.add_user(
            user_email="user@company.com",
            site_url=site,
            role="Member",
            dry_run=False,
            approval_confirmed=True
        )
        assert result["status"] == "success"
        assert result["site_url"] == site

    print(f"✓ User added to {len(sites)} different sites")


async def main():
    """Run all tests."""
    try:
        print("Testing SharePoint Tool Implementation\n")

        await test_proposal_phase()
        await test_dryrun_phase()
        await test_execute_phase()
        await test_different_roles()
        await test_logging()
        await test_approval_flow_sequence()
        await test_multiple_sites()

        print("\n✓ All SharePoint tool tests passed!")
        return 0
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
