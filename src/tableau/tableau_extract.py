import os
import requests
import pandas as pd
import logging
from io import StringIO

class TableauExtractor:
    def __init__(self, auth, data_source_ids, output_config=None):
        self.auth = auth
        self.data_source_ids = data_source_ids
        self.output_config = output_config or {}
        self.api_version = '3.17'

    def _safe_filename(self, name):
        cleaned = ''.join(c if c.isalnum() or c in (' ', '_', '-') else '_' for c in name)
        return cleaned.strip().replace(' ', '_')

    def _write_xml(self, df, file_name):
        output_folder = self.output_config.get('folder', 'output')
        os.makedirs(output_folder, exist_ok=True)
        file_path = os.path.join(output_folder, f"{file_name}.xml")
        df.to_xml(file_path, index=False, root_name='Dataset', row_name='Row', xml_declaration=True, encoding='utf-8')
        logging.info(f"Written XML file: {file_path}")
        return file_path

    def extract_data(self):
        """Extract data from specified Tableau data sources."""
        data_sources = []
        token = self.auth.authenticate()
        headers = self.auth.get_headers(token)

        export_format = self.output_config.get('format', '').lower()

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
            data_url = f"{self.auth.server_url}/api/{self.api_version}/sites/{self.auth.site_id}/datasources/{ds_id}/data?includeAllColumns=true&maxRows=1000000"
            response = requests.get(data_url, headers=headers)
            response.raise_for_status()

            # Parse CSV data
            csv_data = StringIO(response.text)
            df = pd.read_csv(csv_data)

            if export_format == 'xml':
                safe_name = self._safe_filename(metadata['name'])
                self._write_xml(df, safe_name)

            data_sources.append({
                'name': metadata['name'],
                'schema': schema,
                'data': df
            })

            logging.info(f"Extracted data source: {metadata['name']}")

        return data_sources