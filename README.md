# Tableau to Power BI Migration Tool

This tool migrates Tableau datasets to Power BI datasets using REST APIs.

## Prerequisites

- Python 3.8+
- Tableau Server/Online with Personal Access Token
- Azure AD App Registration with Service Principal for Power BI

## Setup

1. Clone or download this repository.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Configure environment variables:
   - Copy `.env.example` to `.env` and fill in your credentials.

4. Update `src/config/config.yaml` with your settings.

## Authentication

### Tableau
- Create a Personal Access Token in Tableau Server/Online.
- Set `TABLEAU_SERVER_URL`, `TABLEAU_PAT_NAME`, `TABLEAU_PAT_SECRET` in `.env`.

### Power BI
- Register an app in Azure AD with Power BI API permissions.
- Set `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, `AZURE_TENANT_ID` in `.env`.

## Usage

Run the migration:
```
python src/main.py
```

This will:
1. Authenticate with Tableau and extract data sources.
2. Transform data to Power BI format.
3. Create Power BI datasets and push data.

## Configuration

Edit `src/config/config.yaml` to specify:
- Tableau site and data sources to migrate.
- Power BI workspace and dataset names.

## Extending the Solution

- Add new transformers in `src/transformers/`.
- Modify authentication in `src/tableau/tableau_auth.py` or `src/powerbi/powerbi_auth.py`.
- Update schema mapping in `src/transformers/schema_mapper.py`.

## Logging

Logs are written to `migration.log` with levels INFO and ERROR.

## Error Handling

The tool handles API errors, authentication failures, and data transformation issues gracefully.