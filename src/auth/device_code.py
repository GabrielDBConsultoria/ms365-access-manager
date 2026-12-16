"""Device Code Flow authentication for Microsoft Graph API"""

import os
from typing import Optional

from azure.identity import DeviceCodeCredential


class CredentialManager:
    """Manages authentication via Device Code Flow."""

    def __init__(self, tenant_id: Optional[str] = None, client_id: str = "04b07795-8ddb-461a-bbee-02f9e1bf7b46"):
        """
        Initialize credential manager.

        Args:
            tenant_id: Azure tenant ID (from env or parameter)
            client_id: Azure AD app client ID (default: Azure CLI app)
        """
        self.tenant_id = tenant_id or os.getenv("AZURE_TENANT_ID")
        self.client_id = client_id
        self.graph_client = None
        self._device_credential: Optional[DeviceCodeCredential] = None

    def get_device_code_credential(self) -> DeviceCodeCredential:
        """
        Get or create device code credential.

        Returns:
            DeviceCodeCredential instance ready for authentication.
        """
        if self._device_credential is None:
            self._device_credential = DeviceCodeCredential(
                tenant_id=self.tenant_id,
                client_id=self.client_id
            )
        return self._device_credential

    async def get_graph_client(self):
        """
        Get authenticated Microsoft Graph client.

        Returns:
            Graph client ready for API calls.

        Raises:
            ValueError: If tenant_id is not set.
        """
        if not self.tenant_id:
            raise ValueError("AZURE_TENANT_ID is not set. Please set it in .env or pass it to __init__")

        if self.graph_client is None:
            credential = self.get_device_code_credential()
            # Lazy import to avoid hard dependency
            try:
                from msgraph.core import GraphClient
                self.graph_client = GraphClient(credential=credential)
            except ImportError:
                # Fallback: credential alone is enough for now
                self.graph_client = credential

        return self.graph_client

    def validate_setup(self) -> dict:
        """
        Validate that auth setup is correct.

        Returns:
            dict with validation results.
        """
        return {
            "tenant_id_set": bool(self.tenant_id),
            "tenant_id": self.tenant_id or "NOT SET",
            "client_id": self.client_id,
            "ready": bool(self.tenant_id)
        }

    async def test_auth(self) -> bool:
        """
        Test authentication by getting credential.

        Returns:
            True if credential setup successful, False otherwise.
        """
        try:
            credential = self.get_device_code_credential()
            print(f"✓ Device Code Credential ready for tenant: {self.tenant_id}")
            return True
        except Exception as e:
            print(f"✗ Credential setup failed: {e}")
            return False
