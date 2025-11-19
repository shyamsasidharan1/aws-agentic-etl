#!/usr/bin/env python3
"""
Simple ETL test script to validate data lake functionality
Extracts data from PostgreSQL RDS and loads to S3 as Parquet
"""

import pandas as pd
import psycopg2
import boto3
from io import StringIO
import os
from datetime import datetime

# Configuration - Update these values
RDS_CONFIG = {
    'host': 'aws-agentic-etl-dev-postgres.ckf6qg220g9z.us-east-1.rds.amazonaws.com',
    'port': 5432,
    'database': 'agentic_etl',
    'username': 'postgres',
    'password': 'YOUR_PASSWORD'  # Update with your RDS password
}

S3_CONFIG = {
    'bucket': 'aws-agentic-etl-dev-datalake-716747745782',
    'region': 'us-east-1'
}

def extract_from_postgres(query, table_name):
    """Extract data from PostgreSQL"""
    print(f"🔄 Extracting data from {table_name}...")
    
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(**RDS_CONFIG)
        
        # Extract data using pandas
        df = pd.read_sql_query(query, conn)
        
        conn.close()
        print(f"✅ Extracted {len(df)} rows from {table_name}")
        return df
        
    except Exception as e:
        print(f"❌ Error extracting from {table_name}: {e}")
        return None

def upload_to_s3(df, s3_key):
    """Upload DataFrame to S3 as Parquet"""
    print(f"🔄 Uploading to S3: {s3_key}")
    
    try:
        # Initialize S3 client
        s3_client = boto3.client('s3', region_name=S3_CONFIG['region'])
        
        # Convert DataFrame to Parquet in memory
        parquet_buffer = StringIO()
        df.to_parquet(parquet_buffer, index=False, engine='pyarrow')
        
        # Upload to S3
        s3_client.put_object(
            Bucket=S3_CONFIG['bucket'],
            Key=s3_key,
            Body=parquet_buffer.getvalue(),
            ContentType='application/octet-stream'
        )
        
        print(f"✅ Uploaded to s3://{S3_CONFIG['bucket']}/{s3_key}")
        return True
        
    except Exception as e:
        print(f"❌ Error uploading to S3: {e}")
        return False

def create_glue_table(table_name, s3_location, columns):
    """Create Glue table definition"""
    print(f"🔄 Creating Glue table: {table_name}")
    
    try:
        glue_client = boto3.client('glue', region_name=S3_CONFIG['region'])
        
        # Prepare table input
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
        
        # Create table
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
    """Main ETL process"""
    print("🚀 Starting Data Lake ETL Test")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Test queries for each table
    test_cases = [
        {
            'name': 'customer_transactions',
            'query': 'SELECT * FROM customer_transactions LIMIT 100;',
            's3_path': 'raw/customer_transactions/',
            'columns': [
                {'Name': 'id', 'Type': 'bigint'},
                {'Name': 'customer_id', 'Type': 'bigint'},
                {'Name': 'transaction_date', 'Type': 'timestamp'},
                {'Name': 'amount', 'Type': 'decimal(10,2)'},
                {'Name': 'transaction_type', 'Type': 'string'},
                {'Name': 'product_category', 'Type': 'string'},
                {'Name': 'store_location', 'Type': 'string'},
                {'Name': 'payment_method', 'Type': 'string'}
            ]
        },
        {
            'name': 'product_catalog', 
            'query': 'SELECT * FROM product_catalog LIMIT 100;',
            's3_path': 'raw/product_catalog/',
            'columns': [
                {'Name': 'product_id', 'Type': 'bigint'},
                {'Name': 'product_name', 'Type': 'string'},
                {'Name': 'category', 'Type': 'string'},
                {'Name': 'brand', 'Type': 'string'},
                {'Name': 'price', 'Type': 'decimal(10,2)'},
                {'Name': 'inventory_count', 'Type': 'bigint'},
                {'Name': 'is_active', 'Type': 'boolean'}
            ]
        }
    ]
    
    # Process each test case
    for test in test_cases:
        print(f"\n📊 Processing {test['name']}")
        
        # Extract from PostgreSQL
        df = extract_from_postgres(test['query'], test['name'])
        if df is None:
            continue
            
        # Generate S3 key with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        s3_key = f"{test['s3_path']}{test['name']}_{timestamp}.parquet"
        
        # Upload to S3
        if upload_to_s3(df, s3_key):
            # Create Glue table
            s3_location = f"s3://{S3_CONFIG['bucket']}/{test['s3_path']}"
            create_glue_table(test['name'], s3_location, test['columns'])
    
    print("\n🎉 Data Lake ETL Test Complete!")
    print("\nNext steps:")
    print("1. Check S3 bucket for uploaded files")
    print("2. Check Glue Data Catalog for tables")
    print("3. Query tables with Athena")

if __name__ == '__main__':
    main()