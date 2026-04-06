import requests
import pandas as pd
import logging
from io import StringIO

class TableauExtractor:
    def __init__(self, auth, data_source_ids):
        self.auth = auth
        self.data_source_ids = data_source_ids
        self.api_version = '3.17'

    def extract_data(self):
        """Extract data from specified Tableau data sources."""
        data_sources = []
        token = self.auth.authenticate()
        headers = self.auth.get_headers(token)

        for ds_id in self.data_source_ids:
            # Get data source metadata
            metadata_url = f"{self.auth.server_url}/api/{self.api_version}/sites/{self.auth.site_id}/datasources/{ds_id}"
            response = requests.get(metadata_url, headers=headers)
            response.raise_for_status()
            metadata = response.json()['datasource']

            # Extract schema (fields)
            fields = metadata['fields']['field']
            schema = [{'name': f['name'], 'type': f.get('dataType', 'string')} for f in fields]

            # Get data as CSV
            data_url = f"{self.auth.server_url}/api/{self.api_version}/sites/{self.auth.site_id}/datasources/{ds_id}/data?includeAllColumns=true&maxRows=1000000"  # Adjust maxRows
            response = requests.get(data_url, headers=headers)
            response.raise_for_status()

            # Parse CSV data
            csv_data = StringIO(response.text)
            df = pd.read_csv(csv_data)

            data_sources.append({
                'name': metadata['name'],
                'schema': schema,
                'data': df
            })

            logging.info(f"Extracted data source: {metadata['name']}")

        return data_sources