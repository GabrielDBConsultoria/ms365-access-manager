"""Tests for MCP Server"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


def test_imports():
    """Test that all server imports work."""
    from server import setup_tools, main
    assert setup_tools is not None
    assert main is not None
    print("✓ Server imports OK")


def test_tools_definition():
    """Test that tools are properly defined."""
    from server import setup_tools
    tools = setup_tools()
    assert len(tools) == 2
    assert tools[0]["name"] == "teams_enable_external_guests"
    assert tools[1]["name"] == "sharepoint_add_user"
    print("✓ Tools properly defined")


def test_auth_imports():
    """Test that auth module imports work."""
    from auth.device_code import CredentialManager
    assert CredentialManager is not None
    print("✓ Auth module imports OK")


def test_logging_imports():
    """Test that audit module imports work."""
    from audit.action_logger import ActionLogger
    assert ActionLogger is not None
    print("✓ Audit module imports OK")


def test_models_imports():
    """Test that models import work."""
    from models.types import Proposal, ActionProposal
    assert Proposal is not None
    assert ActionProposal is not None
    print("✓ Models import OK")


if __name__ == "__main__":
    try:
        test_imports()
        test_tools_definition()
        test_auth_imports()
        test_logging_imports()
        test_models_imports()
        print("\n✓ All tests passed! Ready for integration testing.")
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
