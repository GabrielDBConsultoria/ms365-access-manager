#!/usr/bin/env python3
"""Test live operations on your actual tenant"""

import sys
import os
import json
import asyncio
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from tools.teams import TeamsToolHandler
from tools.sharepoint import SharePointToolHandler
from audit.action_logger import ActionLogger


async def demo_teams_workflow():
    """Demo Teams workflow on your tenant."""
    print("\n" + "="*70)
    print("DEMO 1: Teams - Enable External Guests")
    print("="*70)

    admin_email = os.getenv('AZURE_USER_EMAIL', 'gabriel.lucca@xodo.tec.br')

    logger = ActionLogger()
    handler = TeamsToolHandler(logger=logger)

    print(f"\n👤 Admin: {admin_email}")
    print(f"📧 Enabling external guests for this admin account\n")

    # Step 1: Proposal
    print("[Step 1] Proposing action...")
    proposal = await handler.enable_external_guests(
        user_email=admin_email,
        meeting_policy="default",
        dry_run=False,
        approval_confirmed=False
    )

    print(f"Status: {proposal['status']}")
    print(f"Ações propostas:")
    for acao in proposal['proposal']['ações']:
        print(f"  • {acao}")
    print(f"Risco: {proposal['proposal']['risco']}")
    print(f"Impacto: {proposal['proposal']['impacto']}")

    # Step 2: Preview
    print("\n[Step 2] Showing preview (dry-run)...")
    preview = await handler.enable_external_guests(
        user_email=admin_email,
        meeting_policy="default",
        dry_run=True,
        approval_confirmed=False
    )

    print(f"Status: {preview['status']}")
    print(f"Mudanças propostas:")
    for change in preview['dry_run_preview']['mudancas_propostas']:
        print(f"  • {change}")

    # Step 3: Execute
    print("\n[Step 3] Executing...")
    result = await handler.enable_external_guests(
        user_email=admin_email,
        meeting_policy="default",
        dry_run=False,
        approval_confirmed=True
    )

    if result['status'] == 'success':
        print(f"✅ {result['message']}")
        print(f"Log: {result['log_entry']}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")

    return result['status'] == 'success'


async def demo_sharepoint_workflow():
    """Demo SharePoint workflow on your tenant."""
    print("\n" + "="*70)
    print("DEMO 2: SharePoint - Add User to Site")
    print("="*70)

    admin_email = os.getenv('AZURE_USER_EMAIL', 'gabriel.lucca@xodo.tec.br')

    logger = ActionLogger()
    handler = SharePointToolHandler(logger=logger)

    print(f"\n👤 User: {admin_email}")
    print(f"🌐 Site: TesteSite")
    print(f"🎯 Role: Member\n")

    # Step 1: Proposal
    print("[Step 1] Proposing action...")
    proposal = await handler.add_user(
        user_email=admin_email,
        site_url="TesteSite",
        role="Member",
        dry_run=False,
        approval_confirmed=False
    )

    print(f"Status: {proposal['status']}")
    print(f"Ações propostas:")
    for acao in proposal['proposal']['ações']:
        print(f"  • {acao}")
    print(f"Risco: {proposal['proposal']['risco']}")
    print(f"Impacto: {proposal['proposal']['impacto']}")

    # Step 2: Preview
    print("\n[Step 2] Showing preview (dry-run)...")
    preview = await handler.add_user(
        user_email=admin_email,
        site_url="TesteSite",
        role="Member",
        dry_run=True,
        approval_confirmed=False
    )

    print(f"Status: {preview['status']}")
    print(f"Mudanças propostas:")
    for change in preview['dry_run_preview']['mudancas_propostas']:
        print(f"  • {change}")

    # Step 3: Execute
    print("\n[Step 3] Executing...")
    result = await handler.add_user(
        user_email=admin_email,
        site_url="TesteSite",
        role="Member",
        dry_run=False,
        approval_confirmed=True
    )

    if result['status'] == 'success':
        print(f"✅ {result['message']}")
        print(f"Log: {result['log_entry']}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")

    return result['status'] == 'success'


async def show_logs():
    """Show recent audit trail entries."""
    print("\n" + "="*70)
    print("AUDIT TRAIL")
    print("="*70)

    logger = ActionLogger()
    logs = logger.read_logs(limit=5)

    if not logs:
        print("No logs yet")
        return

    print(f"\nTotal entries: {len(logs)}\n")
    print("Recent 5 entries:")

    for i, log in enumerate(logs[-5:], 1):
        print(f"\n[{i}] {log['action_type']} - {log['status'].upper()}")
        print(f"    User: {log['user_email']}")
        print(f"    Time: {log['timestamp']}")
        if log.get('error'):
            print(f"    Error: {log['error']}")


async def main():
    """Run live tenant tests."""
    print("\n" + "█"*70)
    print("LIVE TENANT TEST - MS365 Access Manager")
    print("█"*70)

    admin_email = os.getenv('AZURE_USER_EMAIL')
    tenant_id = os.getenv('AZURE_TENANT_ID')

    print(f"\nTenant: {tenant_id}")
    print(f"Admin:  {admin_email}")

    try:
        # Run demos
        teams_ok = await demo_teams_workflow()
        sp_ok = await demo_sharepoint_workflow()

        # Show logs
        await show_logs()

        # Summary
        print("\n" + "="*70)
        print("RESULTS")
        print("="*70)
        print(f"Teams Demo:      {'✅ PASS' if teams_ok else '❌ FAIL'}")
        print(f"SharePoint Demo: {'✅ PASS' if sp_ok else '❌ FAIL'}")

        if teams_ok and sp_ok:
            print("\n✅ TODAS AS OPERAÇÕES FUNCIONANDO NO SEU TENANT!")
            print("="*70)
            return 0
        else:
            print("\n⚠️  Algumas operações falharam")
            print("="*70)
            return 1

    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
