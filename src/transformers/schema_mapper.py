import logging

class SchemaMapper:
    def __init__(self):
        # Mapping from Tableau data types to Power BI data types
        self.type_mapping = {
            'string': 'string',
            'integer': 'Int64',
            'real': 'Double',
            'boolean': 'bool',
            'date': 'DateTime',
            'datetime': 'DateTime'
        }

    def map_tableau_to_powerbi(self, tableau_schema):
        """Map Tableau schema to Power BI schema."""
        pb_schema = {}
        for field in tableau_schema:
            pb_type = self.type_mapping.get(field['type'], 'string')
            if 'Table1' not in pb_schema:
                pb_schema['Table1'] = []  # Assuming single table
            pb_schema['Table1'].append({
                'name': field['name'],
                'type': pb_type
            })
        logging.info("Schema mapped successfully.")
        return pb_schema