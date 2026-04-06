import msal
import logging

class PowerBIAuthenticator:
    def __init__(self, client_id, client_secret, tenant_id):
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant_id = tenant_id
        self.scope = ["https://analysis.windows.net/powerbi/api/.default"]

    def authenticate(self):
        """Authenticate using Service Principal and return access token."""
        app = msal.ConfidentialClientApplication(
            self.client_id,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}",
            client_credential=self.client_secret
        )

        result = app.acquire_token_for_client(scopes=self.scope)
        if "access_token" in result:
            logging.info("Power BI authentication successful.")
            return result["access_token"]
        else:
            logging.error(f"Power BI authentication failed: {result.get('error_description')}")
            raise Exception("Power BI authentication failed")