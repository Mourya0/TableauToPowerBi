import requests
import logging

class TableauAuthenticator:
    def __init__(self, server_url, pat_name, pat_secret, site_name):
        self.server_url = server_url
        self.pat_name = pat_name
        self.pat_secret = pat_secret
        self.site_name = site_name
        self.api_version = '3.17'  # Update as needed

    def authenticate(self):
        """Authenticate using Personal Access Token and return token."""
        url = f"{self.server_url}/api/{self.api_version}/auth/signin"
        payload = {
            "credentials": {
                "personalAccessTokenName": self.pat_name,
                "personalAccessTokenSecret": self.pat_secret,
                "site": {
                    "contentUrl": self.site_name
                }
            }
        }
        headers = {'Content-Type': 'application/json'}

        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()

        token = response.json()['credentials']['token']
        site_id = response.json()['credentials']['site']['id']
        self.site_id = site_id
        logging.info("Tableau authentication successful.")
        return token

    def get_headers(self, token):
        return {
            'X-Tableau-Auth': token,
            'Content-Type': 'application/json'
        }