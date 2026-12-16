#!/usr/bin/env python3
"""Test script to verify all imports work correctly."""

import sys

def test_imports():
    """Test all required imports."""
    print("Testing imports...")

    try:
        from azure.identity import DeviceCodeCredential
        print("✓ Azure Identity imports OK")
    except ImportError as e:
        print(f"✗ Azure Identity import failed: {e}")
        return False

    try:
        import msgraph
        print("✓ MsgGraph SDK installed OK")
    except ImportError as e:
        print(f"⚠ MsgGraph SDK may need setup: {e}")
        # Non-fatal for now

    try:
        from mcp.server import Server
        print("✓ MCP imports OK")
    except ImportError as e:
        print(f"✗ MCP import failed: {e}")
        return False

    try:
        import click
        print("✓ Click imports OK")
    except ImportError as e:
        print(f"✗ Click import failed: {e}")
        return False

    try:
        from dotenv import load_dotenv
        print("✓ Python-dotenv imports OK")
    except ImportError as e:
        print(f"✗ Python-dotenv import failed: {e}")
        return False

    return True

if __name__ == "__main__":
    if test_imports():
        print("\n✓ All imports successful!")
        print("Ready for Phase 1")
        sys.exit(0)
    else:
        print("\n✗ Some imports failed. Run: pip install -r requirements.txt")
        sys.exit(1)
