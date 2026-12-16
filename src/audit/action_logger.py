"""Action logging to JSONL format for audit trail"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


class ActionLogger:
    """Logs all actions to JSONL file for audit trail."""

    def __init__(self, log_dir: Optional[str] = None, log_file: str = "actions.log"):
        """
        Initialize action logger.

        Args:
            log_dir: Directory for logs (default: ~/.ms365-ai)
            log_file: Log filename (default: actions.log)
        """
        self.log_dir = Path(log_dir or "~/.ms365-ai").expanduser()
        self.log_file = self.log_dir / log_file
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def log_action(
        self,
        action_type: str,
        user_email: str,
        status: str,
        details: dict,
        graph_api_calls: Optional[list] = None,
        error: Optional[str] = None,
        notes: Optional[str] = None
    ) -> None:
        """
        Log an action to the audit trail.

        Args:
            action_type: Type of action (e.g., 'teams_enable_external_guests')
            user_email: Email of the user performing the action
            status: Status (e.g., 'proposed', 'approved', 'executed', 'failed')
            details: Action-specific details
            graph_api_calls: List of Graph API calls made
            error: Error message if action failed
            notes: Optional notes about the action
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "action_type": action_type,
            "user_email": user_email,
            "status": status,
            "details": details,
            "graph_api_calls": graph_api_calls or [],
            "error": error,
            "notes": notes
        }

        # Write as JSONL (one JSON per line)
        with open(self.log_file, "a") as f:
            f.write(json.dumps(log_entry, default=str) + "\n")

    def read_logs(self, limit: Optional[int] = None) -> list[dict]:
        """
        Read logs from file.

        Args:
            limit: Maximum number of recent logs to return

        Returns:
            List of log entries (most recent first if limit is set)
        """
        if not self.log_file.exists():
            return []

        logs = []
        with open(self.log_file, "r") as f:
            for line in f:
                if line.strip():
                    logs.append(json.loads(line))

        if limit:
            logs = logs[-limit:]

        return logs

    def get_log_file_path(self) -> str:
        """Get full path to log file."""
        return str(self.log_file)
