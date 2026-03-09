from hdbcli import dbapi
import pandas as pandas

#import Database Credentials
from config.db_config import (
    HANA_HOST,
    HANA_PORT,
    HANA_USER,
    HANA_PASSWORD,
    HANA_SCHEMA,
    HANA_TABLE
)

class HanaDataUploader:

    #define constructor
    def __init__(self,schema: str = None):
        self.connection = None
        self.cursor = None
        self.current_schema = schema or HANA_SCHEMA


    #connect to HANA
    def connect(self):
        self.connection = dbapi.connect(
            address=HANA_HOST,
            port=HANA_PORT,
            user=HANA_USER,
            password=HANA_PASSWORD,
            encrypt=True,
            sslValidateCertificate=True
        )
        self.cursor = self.connection.cursor()
        print(f"Connected to SAP HANA")

        #First create schema, then set it
        self.create_schema_if_not_exists()
        self._set_schema(self.current_schema)

    def set_schema(self,schema: str):
        self.cursor.execute(f"SET SCHEMA {schema}")
        self.current_schema = schema
        print(f"Schema set to {schema}")

    def switch_schema(self, schema: str):
        """Public method to switch schema at any point after connecting."""
        if not self.cursor:
            raise RuntimeError("Not connected. Call connect() first.")
        self.create_schema_if_not_exists()
        self._set_schema(schema)

    def create_schema_if_not_exists(self):
        """SAP HANA does not support IF NOT EXISTS — use try/except instead."""
        try:
            self.cursor.execute(f'CREATE SCHEMA "{self.current_schema}"')
            print(f"Schema '{self.current_schema}' created successfully.")
        except Exception as e:
            error_str = str(e).lower()
            # Error code 258 = schema already exists in SAP HANA
            if "258" in str(e) or "already exists" in error_str:
                print(f"Schema '{self.current_schema}' already exists. Skipping.")
            else:
                raise e  # Re-raise unexpected errors

    def create_table(self, df: pd.DataFrame, table: str = None):
        """SAP HANA does not support CREATE TABLE IF NOT EXISTS — use try/except."""
        target_table = table or HANA_TABLE
        columns = df.columns
        column_definitions = [f'"{col}" NVARCHAR(255)' for col in columns]
        columns_sql = ", ".join(column_definitions)

        create_table_query = f'''
        CREATE COLUMN TABLE "{self.current_schema}"."{target_table}" (
            {columns_sql}
        )
        '''
        try:
            self.cursor.execute(create_table_query)
            print(f"Table '{self.current_schema}.{target_table}' created successfully.")
        except Exception as e:
            # Error code 288 = table already exists in SAP HANA
            if "288" in str(e) or "already exists" in str(e).lower():
                print(f"Table '{self.current_schema}.{target_table}' already exists. Skipping.")
            else:
                raise e  # Re-raise unexpected errors

    def upload_csv(self, csv_path: str, table: str = None, schema: str = None):
        """
        Upload a CSV to HANA.
        Optionally override schema and/or table for this specific upload.
        """
        if schema:
            self.current_schema = schema
            self.create_schema_if_not_exists()
            self._set_schema(schema)

        target_table = table or HANA_TABLE

        df = pd.read_csv(csv_path)
        # Clean column names: strip spaces, replace special chars
        df.columns = [col.strip().replace(" ", "_").replace("-", "_") for col in df.columns]
        print(f"CSV Loaded: {df.shape[0]} rows x {df.shape[1]} columns")

        self.create_table(df, target_table)

        columns = df.columns.tolist()
        placeholders = ", ".join(["?"] * len(columns))
        col_names = ", ".join([f'"{c}"' for c in columns])

        insert_query = f'''
        INSERT INTO "{self.current_schema}"."{target_table}"
        ({col_names})
        VALUES ({placeholders})
        '''
        data = [tuple(str(x) if pd.notna(x) else None for x in row) for row in df.values]

        self.cursor.executemany(insert_query, data)
        self.connection.commit()
        print(f"Data uploaded successfully to '{self.current_schema}.{target_table}'")
        print(f"   Total rows inserted: {len(data)}")

    def close_connection(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        print("Connection closed.")
