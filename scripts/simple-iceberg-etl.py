#!/usr/bin/env python3
"""
Simplified Iceberg ETL using filesystem catalog (no Glue catalog complexity)
"""

import os
import pandas as pd
import psycopg2
from pyspark.sql import SparkSession
from pyspark.sql.functions import col
from datetime import datetime

# Configuration
RDS_CONFIG = {
    'host': 'aws-agentic-etl-dev-postgres.ckf6qg220g9z.us-east-1.rds.amazonaws.com',
    'port': 5432,
    'database': 'agentic_etl',
    'user': 'postgres',
    'password': 'NewPassword123'  # Update with your RDS password
}

AWS_CONFIG = {
    'region': 'us-east-1',
    'iceberg_warehouse': 's3://aws-agentic-etl-dev-iceberg-716747745782/',
}

def init_simple_spark():
    """Initialize Spark with filesystem Iceberg catalog"""
    print("🔧 Starting Spark with filesystem Iceberg catalog...")
    
    # Simplified package list - no Glue catalog
    os.environ['PYSPARK_SUBMIT_ARGS'] = (
        '--packages org.apache.iceberg:iceberg-spark-runtime-3.4_2.12:1.4.2,'
        'org.apache.hadoop:hadoop-aws:3.3.4,'
        'com.amazonaws:aws-java-sdk-bundle:1.12.562 pyspark-shell'
    )
    
    spark = SparkSession.builder \
        .appName("SimpleIcebergETL") \
        .master("local[*]") \
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions") \
        .config("spark.sql.catalog.hadoop_catalog", "org.apache.iceberg.spark.SparkCatalog") \
        .config("spark.sql.catalog.hadoop_catalog.type", "hadoop") \
        .config("spark.sql.catalog.hadoop_catalog.warehouse", AWS_CONFIG['iceberg_warehouse']) \
        .config("spark.sql.catalog.hadoop_catalog.io-impl", "org.apache.iceberg.aws.s3.S3FileIO") \
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
        .config("spark.hadoop.fs.s3a.aws.credentials.provider", "com.amazonaws.auth.DefaultAWSCredentialsProviderChain") \
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")
    print("✅ Spark session with filesystem Iceberg catalog initialized")
    return spark

def extract_from_postgres(query, table_name):
    """Extract data from PostgreSQL"""
    print(f"🔄 Extracting from {table_name}...")
    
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

def create_iceberg_table_filesystem(spark, table_name, spark_df):
    """Create Iceberg table using filesystem catalog"""
    print(f"🔄 Creating Iceberg table: {table_name}")
    
    try:
        location = f"{AWS_CONFIG['iceberg_warehouse']}{table_name}"
        
        # Create table with filesystem catalog
        spark_df.writeTo(f"hadoop_catalog.default.{table_name}") \
            .option("path", location) \
            .tableProperty("format-version", "2") \
            .tableProperty("write.parquet.compression-codec", "snappy") \
            .create()
        
        print(f"✅ Created Iceberg table: {table_name}")
        
        # Now register in Glue catalog manually
        register_in_glue(table_name, location, spark_df.schema)
        
        return True
        
    except Exception as e:
        if "already exists" in str(e).lower():
            print(f"ℹ️ Table {table_name} already exists")
            return True
        print(f"❌ Error creating table {table_name}: {e}")
        return False

def register_in_glue(table_name, location, schema):
    """Manually register Iceberg table in Glue catalog"""
    print(f"🔧 Registering {table_name} in Glue catalog...")
    
    try:
        import boto3
        
        glue_client = boto3.client('glue')
        
        # Convert Spark schema to Glue columns
        columns = []
        for field in schema.fields:
            columns.append({
                'Name': field.name,
                'Type': str(field.dataType).lower().replace('type', '')
            })
        
        table_input = {
            'Name': table_name,
            'StorageDescriptor': {
                'Columns': columns,
                'Location': location,
                'InputFormat': 'org.apache.iceberg.mr.mapred.IcebergInputFormat',
                'OutputFormat': 'org.apache.iceberg.mr.mapred.IcebergOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.iceberg.mr.hive.HiveIcebergSerDe'
                }
            },
            'Parameters': {
                'table_type': 'ICEBERG',
                'metadata_location': f'{location}/metadata'
            }
        }
        
        glue_client.create_table(
            DatabaseName='aws-agentic-etl_dev_catalog',
            TableInput=table_input
        )
        
        print(f"✅ Registered {table_name} in Glue catalog")
        
    except glue_client.exceptions.AlreadyExistsException:
        print(f"ℹ️ Table {table_name} already exists in Glue")
    except Exception as e:
        print(f"⚠️ Could not register in Glue: {e}")

def show_table_info(spark, table_name):
    """Show table information"""
    print(f"📊 Table info for {table_name}:")
    
    try:
        # Query from filesystem catalog
        sample_data = spark.sql(f"SELECT * FROM hadoop_catalog.default.{table_name} LIMIT 3")
        sample_data.show()
        
        count = spark.sql(f"SELECT COUNT(*) as total_rows FROM hadoop_catalog.default.{table_name}")
        count.show()
        
    except Exception as e:
        print(f"⚠️ Could not show table info: {e}")

def main():
    """Main simplified Iceberg ETL process"""
    print("🚀 Starting Simplified Iceberg ETL")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Initialize Spark
    spark = init_simple_spark()
    
    # Test with customer_transactions
    query = 'SELECT * FROM customer_transactions LIMIT 20;'
    table_name = 'customer_transactions'
    
    print(f"\n📊 Processing: {table_name}")
    
    # Extract from PostgreSQL
    pandas_df = extract_from_postgres(query, table_name)
    if pandas_df is None:
        print("❌ Failed to extract data")
        return
    
    # Convert to Spark DataFrame with proper type casting
    temp_df = spark.createDataFrame(pandas_df)
    
    # Cast to proper types
    spark_df = temp_df.select([
        col("id").cast("bigint"),
        col("customer_id").cast("bigint"), 
        col("transaction_date").cast("timestamp"),
        col("amount").cast("decimal(10,2)"),
        col("transaction_type").cast("string"),
        col("product_category").cast("string"),
        col("store_location").cast("string"),
        col("payment_method").cast("string"),
        col("created_at").cast("timestamp"),
        col("updated_at").cast("timestamp")
    ])
    
    # Create Iceberg table
    if create_iceberg_table_filesystem(spark, table_name, spark_df):
        show_table_info(spark, table_name)
    
    print("\n🎉 Simplified Iceberg ETL Complete!")
    print("✅ Check S3 bucket: aws s3 ls s3://aws-agentic-etl-dev-iceberg-716747745782/customer_transactions/ --recursive")
    print("✅ Check Glue catalog for registered table")
    
    # Stop Spark
    spark.stop()

if __name__ == '__main__':
    main()