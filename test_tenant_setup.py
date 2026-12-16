#!/usr/bin/env python3
"""Test tenant setup and credentials"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from auth.device_code import CredentialManager


def test_credentials():
    """Test that credentials are properly configured."""
    print("="*70)
    print("TENANT SETUP VERIFICATION")
    print("="*70 + "\n")

    # Check .env file
    print("[1/4] Checking .env file...")
    env_path = Path('.env')
    if not env_path.exists():
        print("✗ .env file not found")
        return False
    print("✓ .env file found")

    # Load and display credentials
    print("\n[2/4] Loading credentials...")
    cred_manager = CredentialManager()
    validation = cred_manager.validate_setup()

    print(f"  Tenant ID: {validation['tenant_id']}")
    print(f"  Admin Email: {os.getenv('AZURE_USER_EMAIL', 'NOT SET')}")

    if not validation['tenant_id_set']:
        print("✗ Tenant ID not set")
        return False
    print("✓ Credentials loaded")

    # Verify credential manager
    print("\n[3/4] Validating credential manager...")
    credential = cred_manager.get_device_code_credential()
    if credential:
        print("✓ Device Code Credential ready")
    else:
        print("✗ Failed to create credential")
        return False

    # Summary
    print("\n[4/4] Summary...")
    print(f"  Tenant: {validation['tenant_id']}")
    print(f"  Client ID: {validation['client_id']}")
    print(f"  Status: Ready for authentication")

    return True


def main():
    """Run tenant setup test."""
    try:
        if test_credentials():
            print("\n" + "="*70)
            print("✅ TENANT SETUP VERIFIED")
            print("="*70)
            print("\nNext steps:")
            print("1. Run: python main.py")
            print("2. When prompted, approve the Device Code Flow in your browser")
            print("3. Connect to Claude Pro")
            print("4. Try: 'Enable external guests for gabriel.lucca@xodo.tec.br'")
            print("\n🚀 You're ready to use MS365 Access Manager!")
            return 0
        else:
            print("\n✗ Setup verification failed")
            return 1
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
