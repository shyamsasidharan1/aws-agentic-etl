#!/usr/bin/env python3
"""
Simple ETL test - Extract from PostgreSQL, Load to S3 as Parquet
This validates the basic pipeline without Iceberg complexity
"""

import pandas as pd
import psycopg2
import boto3
from io import BytesIO
from datetime import datetime

# Configuration
RDS_CONFIG = {
    'host': 'aws-agentic-etl-dev-postgres.ckf6qg220g9z.us-east-1.rds.amazonaws.com',
    'port': 5432,
    'database': 'agentic_etl',
    'user': 'postgres',
    'password': 'NewPassword123'  # Update with your RDS password
}

S3_CONFIG = {
    'bucket': 'aws-agentic-etl-dev-datalake-716747745782',
    'region': 'us-east-1'
}

def extract_from_postgres(query, table_name):
    """Extract data from PostgreSQL"""
    print(f"🔄 Extracting data from {table_name}...")
    
    try:
        conn_config = RDS_CONFIG.copy()
        conn_config['sslmode'] = 'require'
        conn_config['sslrootcert'] = 'CERT_NONE'
        
        conn = psycopg2.connect(**conn_config)
        df = pd.read_sql_query(query, conn)
        conn.close()
        print(f"✅ Extracted {len(df)} rows from {table_name}")
        return df
        
    except Exception as e:
        print(f"❌ Error extracting from {table_name}: {e}")
        return None

def upload_to_s3_parquet(df, s3_key):
    """Upload DataFrame to S3 as Parquet"""
    print(f"🔄 Uploading to S3: {s3_key}")
    
    try:
        s3_client = boto3.client('s3', region_name=S3_CONFIG['region'])
        
        # Convert DataFrame to Parquet in memory
        parquet_buffer = BytesIO()
        df.to_parquet(parquet_buffer, index=False, engine='pyarrow')
        parquet_buffer.seek(0)
        
        # Upload to S3
        s3_client.upload_fileobj(
            parquet_buffer,
            S3_CONFIG['bucket'],
            s3_key,
            ExtraArgs={'ContentType': 'application/octet-stream'}
        )
        
        print(f"✅ Uploaded to s3://{S3_CONFIG['bucket']}/{s3_key}")
        return True
        
    except Exception as e:
        print(f"❌ Error uploading to S3: {e}")
        return False

def create_glue_table(table_name, s3_location, df):
    """Create Glue table definition"""
    print(f"🔄 Creating Glue table: {table_name}")
    
    try:
        glue_client = boto3.client('glue', region_name=S3_CONFIG['region'])
        
        # Convert pandas dtypes to Glue types
        def pandas_to_glue_type(dtype):
            if 'int' in str(dtype):
                return 'bigint'
            elif 'float' in str(dtype):
                return 'double'
            elif 'datetime' in str(dtype):
                return 'timestamp'
            elif 'bool' in str(dtype):
                return 'boolean'
            else:
                return 'string'
        
        # Generate columns from DataFrame
        columns = []
        for col_name, dtype in df.dtypes.items():
            columns.append({
                'Name': col_name,
                'Type': pandas_to_glue_type(dtype)
            })
        
        table_input = {
            'Name': table_name,
            'StorageDescriptor': {
                'Columns': columns,
                'Location': s3_location,
                'InputFormat': 'org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
                }
            },
            'TableType': 'EXTERNAL_TABLE'
        }
        
        glue_client.create_table(
            DatabaseName='aws-agentic-etl_dev_catalog',
            TableInput=table_input
        )
        
        print(f"✅ Created Glue table: {table_name}")
        return True
        
    except glue_client.exceptions.AlreadyExistsException:
        print(f"ℹ️  Table {table_name} already exists in Glue")
        return True
    except Exception as e:
        print(f"❌ Error creating Glue table: {e}")
        return False

def main():
    """Main simple ETL process"""
    print("🚀 Starting Simple ETL Test")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Test with customer_transactions
    query = 'SELECT * FROM customer_transactions LIMIT 20;'
    table_name = 'customer_transactions'
    
    print(f"\n📊 Processing {table_name}")
    
    # Extract from PostgreSQL
    df = extract_from_postgres(query, table_name)
    if df is None:
        return
        
    # Generate S3 key with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    s3_key = f"simple-etl/{table_name}/{table_name}_{timestamp}.parquet"
    
    # Upload to S3
    if upload_to_s3_parquet(df, s3_key):
        # Create Glue table
        s3_location = f"s3://{S3_CONFIG['bucket']}/simple-etl/{table_name}/"
        create_glue_table(f"{table_name}_simple", s3_location, df)
    
    print("\n🎉 Simple ETL Test Complete!")
    print("\nNext steps:")
    print("1. Check S3 bucket for uploaded files:")
    print(f"   aws s3 ls s3://{S3_CONFIG['bucket']}/simple-etl/{table_name}/ --recursive")
    print("2. Check Glue Data Catalog for tables")
    print("3. Query with Athena:")
    print(f"   SELECT * FROM {table_name}_simple LIMIT 10;")

if __name__ == '__main__':
    main()