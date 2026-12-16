"""MCP Server for MS365 Access Manager"""

import json
import logging
from typing import Any

from tools.teams import TeamsToolHandler
from tools.sharepoint import SharePointToolHandler

logger = logging.getLogger(__name__)

# Global handlers
teams_handler = TeamsToolHandler()
sharepoint_handler = SharePointToolHandler()


def setup_tools() -> list[dict]:
    """Define MCP tools for Claude."""
    return [
        {
            "name": "teams_enable_external_guests",
            "description": "Enable external guest access in Teams for a user. 4-step approval flow: propose → approve → preview → confirm → execute.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_email": {
                        "type": "string",
                        "description": "Email of the user to enable external guests for (e.g., user@company.com)"
                    },
                    "meeting_policy": {
                        "type": "string",
                        "description": "Teams meeting policy name (default: 'default')",
                        "default": "default"
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "If true, show preview without executing. If false, execute changes.",
                        "default": False
                    },
                    "approval_confirmed": {
                        "type": "boolean",
                        "description": "If true, user has confirmed the action. Only set after user approval.",
                        "default": False
                    }
                },
                "required": ["user_email"]
            }
        },
        {
            "name": "sharepoint_add_user",
            "description": "Add a user to a SharePoint site with specified role. 4-step approval flow: propose → approve → preview → confirm → execute.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_email": {
                        "type": "string",
                        "description": "Email of the user to add (e.g., user@company.com)"
                    },
                    "site_url": {
                        "type": "string",
                        "description": "SharePoint site URL or name (e.g., https://company.sharepoint.com/sites/Sales or 'Sales')"
                    },
                    "role": {
                        "type": "string",
                        "enum": ["Member", "Owner", "Viewer"],
                        "description": "Role to assign (Member=Contribute, Owner=Full Control, Viewer=Read Only)",
                        "default": "Member"
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "If true, show preview without executing. If false, execute changes.",
                        "default": False
                    },
                    "approval_confirmed": {
                        "type": "boolean",
                        "description": "If true, user has confirmed the action. Only set after user approval.",
                        "default": False
                    }
                },
                "required": ["user_email", "site_url"]
            }
        }
    ]


async def handle_teams_enable_external_guests(args: dict) -> str:
    """
    Handle Teams external guests enablement.

    Implements 4-step approval flow:
    1. Propose (dry_run=False, approval_confirmed=False) → asks for approval
    2. Approve (user says yes) → then call with dry_run=True
    3. Preview (dry_run=True, approval_confirmed=False) → shows changes
    4. Confirm (user says yes) → then call with approval_confirmed=True
    5. Execute (approval_confirmed=True) → applies changes
    """
    try:
        result = await teams_handler.enable_external_guests(
            user_email=args.get("user_email"),
            meeting_policy=args.get("meeting_policy", "default"),
            dry_run=args.get("dry_run", False),
            approval_confirmed=args.get("approval_confirmed", False)
        )
        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "action_type": "teams_enable_external_guests",
            "error": str(e)
        })


async def handle_sharepoint_add_user(args: dict) -> str:
    """
    Handle SharePoint user addition.

    Implements 4-step approval flow:
    1. Propose (dry_run=False, approval_confirmed=False) → asks for approval
    2. Approve (user says yes) → then call with dry_run=True
    3. Preview (dry_run=True, approval_confirmed=False) → shows changes
    4. Confirm (user says yes) → then call with approval_confirmed=True
    5. Execute (approval_confirmed=True) → applies changes
    """
    try:
        result = await sharepoint_handler.add_user(
            user_email=args.get("user_email"),
            site_url=args.get("site_url"),
            role=args.get("role", "Member"),
            dry_run=args.get("dry_run", False),
            approval_confirmed=args.get("approval_confirmed", False)
        )
        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "action_type": "sharepoint_add_user",
            "error": str(e)
        })


async def call_tool(name: str, arguments: dict) -> str:
    """Route tool calls to appropriate handlers."""
    if name == "teams_enable_external_guests":
        return await handle_teams_enable_external_guests(arguments)
    elif name == "sharepoint_add_user":
        return await handle_sharepoint_add_user(arguments)
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Start the MCP server."""
    logger.info("MS365 Access Manager MCP Server initialized")
    logger.info(f"Tools available: {len(setup_tools())}")
    return True


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
