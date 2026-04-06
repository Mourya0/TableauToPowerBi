import requests
import json
import logging

class PowerBIDatasetCreator:
    def __init__(self, auth, workspace_id):
        self.auth = auth
        self.workspace_id = workspace_id
        self.base_url = "https://api.powerbi.com/v1.0/myorg"

    def create_dataset(self, name, schema):
        """Create a Power BI dataset with the given schema."""
        token = self.auth.authenticate()
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        # Build dataset schema
        tables = []
        for table_name, columns in schema.items():
            table = {
                "name": table_name,
                "columns": [{"name": col['name'], "dataType": col['type']} for col in columns]
            }
            tables.append(table)

        payload = {
            "name": name,
            "tables": tables
        }

        url = f"{self.base_url}/groups/{self.workspace_id}/datasets"
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        dataset_id = response.json()['id']
        logging.info(f"Created Power BI dataset: {name}")
        return dataset_id

    def push_data(self, dataset_id, data_df):
        """Push data rows to the dataset."""
        token = self.auth.authenticate()
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        # Assuming single table named 'Table1'
        table_name = 'Table1'

        rows = data_df.to_dict('records')

        payload = {
            "rows": rows
        }

        url = f"{self.base_url}/groups/{self.workspace_id}/datasets/{dataset_id}/tables/{table_name}/rows"
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        logging.info(f"Pushed {len(rows)} rows to dataset {dataset_id}")