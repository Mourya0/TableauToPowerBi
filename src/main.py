import os
import logging
from dotenv import load_dotenv
from tableau.tableau_auth import TableauAuthenticator
from tableau.tableau_extract import TableauExtractor
from powerbi.powerbi_auth import PowerBIAuthenticator
from powerbi.powerbi_dataset import PowerBIDatasetCreator
from transformers.schema_mapper import SchemaMapper
import yaml

# Load environment variables
load_dotenv()

# Load config
config_path = os.path.join(os.path.dirname(__file__), 'config', 'config.yaml')
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# Setup logging
logging.basicConfig(filename='migration.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    try:
        # Validate required environment variables
        required_env_vars = [
            'TABLEAU_SERVER_URL', 'TABLEAU_PAT_NAME', 'TABLEAU_PAT_SECRET',
            'AZURE_CLIENT_ID', 'AZURE_CLIENT_SECRET', 'AZURE_TENANT_ID'
        ]
        missing_vars = [var for var in required_env_vars if not os.getenv(var)]
        if missing_vars:
            logging.error(f"Missing required environment variables: {', '.join(missing_vars)}")
            logging.error("Please set these in your .env file. See .env.example for reference.")
            raise ValueError(f"Missing environment variables: {missing_vars}")

        # Authenticate Tableau
        tableau_auth = TableauAuthenticator(
            server_url=os.getenv('TABLEAU_SERVER_URL'),
            pat_name=os.getenv('TABLEAU_PAT_NAME'),
            pat_secret=os.getenv('TABLEAU_PAT_SECRET'),
            site_name=config['tableau']['site_name']
        )
        tableau_token = tableau_auth.authenticate()

        # Extract Tableau data
        extractor = TableauExtractor(
            tableau_auth,
            config['tableau']['data_sources'],
            config.get('output', {})
        )
        data_sources = extractor.extract_data()

        # Authenticate Power BI
        powerbi_auth = PowerBIAuthenticator(
            client_id=os.getenv('AZURE_CLIENT_ID'),
            client_secret=os.getenv('AZURE_CLIENT_SECRET'),
            tenant_id=os.getenv('AZURE_TENANT_ID')
        )
        powerbi_token = powerbi_auth.authenticate()

        # Transform and create Power BI datasets
        schema_mapper = SchemaMapper()
        dataset_creator = PowerBIDatasetCreator(powerbi_auth, config['powerbi']['workspace_id'])

        for ds in data_sources:
            # Map schema
            pb_schema = schema_mapper.map_tableau_to_powerbi(ds['schema'])

            # Create dataset
            dataset_id = dataset_creator.create_dataset(ds['name'], pb_schema)

            # Push data
            dataset_creator.push_data(dataset_id, ds['data'])

        logging.info("Migration completed successfully.")

    except Exception as e:
        logging.error(f"Migration failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()