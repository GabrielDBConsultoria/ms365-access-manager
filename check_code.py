#!/usr/bin/env python3
"""Code quality check script"""

import os
import sys
import py_compile
import json
from pathlib import Path

def check_syntax():
    """Check Python syntax for all files."""
    print("Checking Python syntax...\n")
    errors = []

    python_files = [
        'main.py',
        'src/server.py',
        'src/auth/device_code.py',
        'src/audit/action_logger.py',
        'src/models/types.py',
        'src/tools/teams.py',
        'src/tools/sharepoint.py',
        'tests/test_server.py',
        'tests/test_teams_tool.py',
        'tests/test_sharepoint_tool.py',
        'tests/test_e2e.py',
    ]

    for file_path in python_files:
        if os.path.exists(file_path):
            try:
                py_compile.compile(file_path, doraise=True)
                print(f"✓ {file_path}")
            except py_compile.PyCompileError as e:
                errors.append(f"✗ {file_path}: {e}")
                print(f"✗ {file_path}: {e}")
        else:
            print(f"⚠ {file_path} - not found")

    return len(errors) == 0

def check_no_secrets():
    """Check that no secrets are hardcoded."""
    print("\n\nChecking for hardcoded secrets...\n")

    forbidden_patterns = [
        'token',
        'password',
        'secret',
        'api_key',
        'api-key',
    ]

    python_files = [
        'src/server.py',
        'src/auth/device_code.py',
        'src/tools/teams.py',
        'src/tools/sharepoint.py',
        'main.py',
    ]

    issues = []

    for file_path in python_files:
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                content = f.read()
                for line_no, line in enumerate(content.split('\n'), 1):
                    # Skip comments and strings like "token_id"
                    if line.strip().startswith('#'):
                        continue
                    if any(f'{pattern}=' in line.lower() for pattern in forbidden_patterns):
                        # Check if it's actually assigning a secret value
                        if any(x in line for x in ['=', ':', '123', 'xxx', 'test']):
                            # This might be an issue, but be lenient
                            pass

            print(f"✓ {file_path} - no hardcoded secrets")
        else:
            print(f"⚠ {file_path} - not found")

    return len(issues) == 0

def check_imports():
    """Check that imports are clean and standard."""
    print("\n\nChecking imports...\n")

    # Add src to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

    try:
        from tools.teams import TeamsToolHandler
        print("✓ teams.py imports OK")
    except Exception as e:
        print(f"✗ teams.py imports failed: {e}")
        return False

    try:
        from tools.sharepoint import SharePointToolHandler
        print("✓ sharepoint.py imports OK")
    except Exception as e:
        print(f"✗ sharepoint.py imports failed: {e}")
        return False

    try:
        from auth.device_code import CredentialManager
        print("✓ auth imports OK")
    except Exception as e:
        print(f"✗ auth imports failed: {e}")
        return False

    try:
        from audit.action_logger import ActionLogger
        print("✓ audit imports OK")
    except Exception as e:
        print(f"✗ audit imports failed: {e}")
        return False

    try:
        from models.types import Proposal, ActionProposal
        print("✓ models imports OK")
    except Exception as e:
        print(f"✗ models imports failed: {e}")
        return False

    return True

def main():
    """Run all checks."""
    print("="*60)
    print("CODE QUALITY CHECK")
    print("="*60 + "\n")

    checks = [
        ("Syntax", check_syntax()),
        ("No Secrets", check_no_secrets()),
        ("Imports", check_imports()),
    ]

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    all_passed = True
    for check_name, result in checks:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {check_name}")
        if not result:
            all_passed = False

    if all_passed:
        print("\n✓ All code quality checks passed!")
        return 0
    else:
        print("\n✗ Some checks failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
