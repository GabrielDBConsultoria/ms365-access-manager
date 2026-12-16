#!/usr/bin/env python3
"""Claude Assistant for MS365 Access Manager - processes natural language commands"""

import sys
import os
import re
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


class MS365Assistant:
    """Assistant that processes natural language M365 commands"""

    def __init__(self):
        """Initialize assistant."""
        self.logger = ActionLogger()
        self.teams = TeamsToolHandler(logger=self.logger)
        self.sharepoint = SharePointToolHandler(logger=self.logger)

    async def process_command(self, command: str) -> dict:
        """
        Process a natural language command.

        Examples:
        - "Habilite external guests para gabriel.lucca@xodo.tec.br"
        - "Adicione maria@empresa.com ao site Vendas como Member"
        - "Enable external guests for user@company.com"
        - "Add john@company.com to Sales site as Owner"
        """
        command_lower = command.lower()

        # Detect Teams commands
        if any(x in command_lower for x in ['external guest', 'external guests', 'reunião', 'meeting', 'teams']):
            return await self._handle_teams_command(command)

        # Detect SharePoint commands
        elif any(x in command_lower for x in ['sharepoint', 'site', 'adicione', 'add ', 'site access']):
            return await self._handle_sharepoint_command(command)

        else:
            return {
                "status": "error",
                "error": "Comando não reconhecido",
                "help": "Exemplos de comandos suportados:\n"
                        "- 'Habilite external guests para email@empresa.com'\n"
                        "- 'Adicione email@empresa.com ao site NomeSite como Member'"
            }

    async def _handle_teams_command(self, command: str) -> dict:
        """Handle Teams-related commands."""
        # Extract email from command
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        emails = re.findall(email_pattern, command)

        if not emails:
            return {
                "status": "error",
                "error": "Email não encontrado no comando",
                "example": "Habilite external guests para gabriel.lucca@xodo.tec.br"
            }

        user_email = emails[0]

        # Proposal
        proposal = await self.teams.enable_external_guests(
            user_email=user_email,
            dry_run=False,
            approval_confirmed=False
        )

        return {
            "action": "teams_enable_external_guests",
            "user_email": user_email,
            "phase": "proposal",
            "proposal": proposal
        }

    async def _handle_sharepoint_command(self, command: str) -> dict:
        """Handle SharePoint-related commands."""
        # Extract email
        email_pattern = r'[\w\.-]+@[\w\.-]+'
        emails = re.findall(email_pattern, command)

        if not emails:
            return {
                "status": "error",
                "error": "Email não encontrado",
                "example": "Adicione maria@empresa.com ao site Vendas como Member"
            }

        user_email = emails[0]

        # Extract site name (after "site" or "ao site")
        site_pattern = r'(?:ao site|to site|site\s+)(["\']?)(\w+)\1'
        site_match = re.search(site_pattern, command, re.IGNORECASE)

        if not site_match:
            # Try to find any quoted text or word after common patterns
            patterns = [r'(?:site|ao)\s+(\w+)', r'(\w+)\s+(?:site|como)']
            for pattern in patterns:
                matches = re.findall(pattern, command, re.IGNORECASE)
                if matches:
                    site_name = matches[0]
                    if site_name.lower() not in ['como', 'member', 'owner', 'viewer']:
                        break
        else:
            site_name = site_match.group(2)

        if not site_name:
            return {
                "status": "error",
                "error": "Nome do site não encontrado",
                "example": "Adicione maria@empresa.com ao site Vendas como Member"
            }

        # Extract role
        role = "Member"  # default
        if "owner" in command.lower():
            role = "Owner"
        elif "viewer" in command.lower():
            role = "Viewer"
        elif "member" in command.lower():
            role = "Member"

        # Proposal
        proposal = await self.sharepoint.add_user(
            user_email=user_email,
            site_url=site_name,
            role=role,
            dry_run=False,
            approval_confirmed=False
        )

        return {
            "action": "sharepoint_add_user",
            "user_email": user_email,
            "site_url": site_name,
            "role": role,
            "phase": "proposal",
            "proposal": proposal
        }

    async def execute_proposal(self, context: dict) -> dict:
        """Execute a previously proposed action."""
        action = context.get("action")
        user_email = context.get("user_email")

        if action == "teams_enable_external_guests":
            # Dry-run
            preview = await self.teams.enable_external_guests(
                user_email=user_email,
                dry_run=True,
                approval_confirmed=False
            )
            return {
                "phase": "preview",
                "preview": preview,
                "action": action,
                "user_email": user_email
            }

        elif action == "sharepoint_add_user":
            # Dry-run
            preview = await self.sharepoint.add_user(
                user_email=user_email,
                site_url=context.get("site_url"),
                role=context.get("role", "Member"),
                dry_run=True,
                approval_confirmed=False
            )
            return {
                "phase": "preview",
                "preview": preview,
                "action": action,
                "user_email": user_email
            }

    async def confirm_execution(self, context: dict) -> dict:
        """Execute the action after confirmation."""
        action = context.get("action")
        user_email = context.get("user_email")

        if action == "teams_enable_external_guests":
            result = await self.teams.enable_external_guests(
                user_email=user_email,
                dry_run=False,
                approval_confirmed=True
            )
            return {
                "phase": "executed",
                "result": result,
                "action": action
            }

        elif action == "sharepoint_add_user":
            result = await self.sharepoint.add_user(
                user_email=user_email,
                site_url=context.get("site_url"),
                role=context.get("role", "Member"),
                dry_run=False,
                approval_confirmed=True
            )
            return {
                "phase": "executed",
                "result": result,
                "action": action
            }


async def main():
    """Interactive assistant mode."""
    print("\n" + "="*70)
    print("MS365 ACCESS MANAGER - CLAUDE ASSISTANT")
    print("="*70)

    admin_email = os.getenv('AZURE_USER_EMAIL')
    tenant_id = os.getenv('AZURE_TENANT_ID')

    print(f"\nTenant: {tenant_id}")
    print(f"Admin:  {admin_email}")
    print("\n" + "-"*70)
    print("Exemplos de comandos:")
    print("  • 'Habilite external guests para gabriel.lucca@xodo.tec.br'")
    print("  • 'Adicione maria@empresa.com ao site Vendas como Member'")
    print("  • 'Add john@company.com to Sales site as Owner'")
    print("  • 'sair' para encerrar")
    print("-"*70 + "\n")

    assistant = MS365Assistant()
    command_context = None

    while True:
        try:
            user_input = input("\n📝 Seu comando: ").strip()

            if user_input.lower() in ['sair', 'exit', 'quit']:
                print("\n👋 Até logo!")
                break

            if not user_input:
                continue

            # Process command
            if user_input.lower() in ['aprova', 'approve', 'yes', 'sim']:
                if not command_context:
                    print("❌ Nenhum comando pendente de aprovação")
                    continue

                print("\n⏳ Gerando preview (dry-run)...")
                preview_result = await assistant.execute_proposal(command_context)

                print("\n" + "="*70)
                print("PREVIEW (O que vai ser feito)")
                print("="*70)

                preview = preview_result.get("preview", {})
                if "dry_run_preview" in preview:
                    print("\nMudanças propostas:")
                    for change in preview["dry_run_preview"].get("mudancas_propostas", []):
                        print(f"  • {change}")

                print(f"\n⚠️  Aprova a execução dessa mudança? (sim/não)")
                confirm = input(">>> ").strip().lower()

                if confirm in ['sim', 'yes', 'approve', 's', 'y']:
                    print("\n⏳ Executando...")
                    exec_result = await assistant.confirm_execution(command_context)

                    result = exec_result.get("result", {})
                    if result.get("status") == "success":
                        print(f"\n✅ {result.get('message', 'Sucesso!')}")
                    else:
                        print(f"\n❌ {result.get('error', 'Erro na execução')}")

                    command_context = None
                else:
                    print("\n❌ Operação cancelada")
                    command_context = None

            else:
                print("\n⏳ Processando comando...")
                result = await assistant.process_command(user_input)

                if result.get("status") == "error":
                    print(f"\n❌ Erro: {result.get('error')}")
                    if "help" in result:
                        print(f"\n{result['help']}")
                else:
                    command_context = result

                    proposal = result.get("proposal", {})
                    if "proposal" in proposal:
                        print("\n" + "="*70)
                        print("PROPOSTA DE AÇÃO")
                        print("="*70)

                        print(f"\nAções:")
                        for acao in proposal["proposal"].get("ações", []):
                            print(f"  • {acao}")

                        print(f"\nRisco: {proposal['proposal'].get('risco', 'N/A')}")
                        print(f"Impacto: {proposal['proposal'].get('impacto', 'N/A')}")

                        print(f"\n🔒 Aprova essa ação? (sim/não)")
                        approve = input(">>> ").strip().lower()

                        if approve in ['sim', 'yes', 'approve', 's', 'y']:
                            print("\n✅ Aprovado! Digite 'aprova' para ver preview")
                        else:
                            print("\n❌ Ação cancelada")
                            command_context = None

        except KeyboardInterrupt:
            print("\n\n👋 Até logo!")
            break
        except Exception as e:
            print(f"\n❌ Erro: {e}")
            command_context = None


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Encerrado")
