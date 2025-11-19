#!/usr/bin/env python3
"""
Local Spark Iceberg ETL - Runs on your machine
"""

import os
import pandas as pd
import psycopg2
from pyspark.sql import SparkSession
from pyspark.sql.types import *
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
    'glue_database': 'aws-agentic-etl_dev_catalog'
}

def init_local_spark():
    """Initialize local Spark session with Iceberg"""
    print("🔧 Starting local Spark session...")
    
    # Set environment variables for local Spark with correct AWS SDK versions
    os.environ['PYSPARK_SUBMIT_ARGS'] = (
        '--packages org.apache.iceberg:iceberg-spark-runtime-3.4_2.12:1.4.2,'
        'org.apache.hadoop:hadoop-aws:3.3.4,'
        'software.amazon.awssdk:bundle:2.20.18,'
        'software.amazon.awssdk:url-connection-client:2.20.18 pyspark-shell'
    )
    
    spark = SparkSession.builder \
        .appName("LocalIcebergETL") \
        .master("local[*]") \
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions") \
        .config("spark.sql.catalog.glue", "org.apache.iceberg.spark.SparkCatalog") \
        .config("spark.sql.catalog.glue.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog") \
        .config("spark.sql.catalog.glue.warehouse", AWS_CONFIG['iceberg_warehouse']) \
        .config("spark.sql.catalog.glue.io-impl", "org.apache.iceberg.aws.s3.S3FileIO") \
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
        .config("spark.hadoop.fs.s3a.aws.credentials.provider", "com.amazonaws.auth.DefaultAWSCredentialsProviderChain") \
        .config("spark.sql.catalog.glue.glue.skip-name-validation", "true") \
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
        .config("spark.sql.adaptive.enabled", "true") \
        .getOrCreate()
    
    # Set log level to reduce noise
    spark.sparkContext.setLogLevel("WARN")
    
    print("✅ Local Spark session initialized")
    print(f"🏠 Running on: {spark.sparkContext.master}")
    print(f"💾 Using cores: {spark.sparkContext.defaultParallelism}")
    
    return spark

def extract_from_postgres(query, table_name):
    """Extract data from PostgreSQL"""
    print(f"🔄 Extracting from {table_name}...")
    
    try:
        # Add SSL configuration for RDS
        conn_config = RDS_CONFIG.copy()
        conn_config['sslmode'] = 'require'
        conn_config['sslrootcert'] = 'CERT_NONE'  # For testing - not for production
        
        conn = psycopg2.connect(**conn_config)
        df = pd.read_sql_query(query, conn)
        conn.close()
        print(f"✅ Extracted {len(df)} rows from {table_name}")
        return df
    except Exception as e:
        print(f"❌ Error extracting from {table_name}: {e}")
        return None

def create_iceberg_table_local(spark, table_name, spark_df):
    """Create Iceberg table using local Spark"""
    print(f"🔄 Creating Iceberg table: {table_name}")
    
    try:
        location = f"{AWS_CONFIG['iceberg_warehouse']}{table_name}"
        
        # Create table (quote database name for underscores)
        spark_df.writeTo(f"glue.`{AWS_CONFIG['glue_database']}.{table_name}`") \
            .option("path", location) \
            .tableProperty("format-version", "2") \
            .tableProperty("write.parquet.compression-codec", "snappy") \
            .tableProperty("write.target-file-size-bytes", "134217728") \
            .create()
        
        print(f"✅ Created Iceberg table: {table_name}")
        return True
    except Exception as e:
        if "already exists" in str(e).lower():
            print(f"ℹ️ Table {table_name} already exists")
            return True
        print(f"❌ Error creating table {table_name}: {e}")
        return False

def append_to_iceberg_table_local(spark, table_name, spark_df):
    """Append data to Iceberg table using local Spark"""
    print(f"🔄 Appending to {table_name}...")
    
    try:
        spark_df.writeTo(f"glue.`{AWS_CONFIG['glue_database']}.{table_name}`").append()
        print(f"✅ Appended data to {table_name}")
        return True
    except Exception as e:
        print(f"❌ Error appending to {table_name}: {e}")
        return False

def show_table_info(spark, table_name):
    """Show table information and sample data"""
    print(f"📊 Table info for {table_name}:")
    
    try:
        # Show sample data
        sample_data = spark.sql(f"SELECT * FROM glue.`{AWS_CONFIG['glue_database']}.{table_name}` LIMIT 3")
        sample_data.show()
        
        # Show row count
        count = spark.sql(f"SELECT COUNT(*) as total_rows FROM glue.`{AWS_CONFIG['glue_database']}.{table_name}`")
        count.show()
        
    except Exception as e:
        print(f"⚠️ Could not show table info: {e}")

def main():
    """Main local Spark ETL process"""
    print("🚀 Starting Local Spark Iceberg ETL")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Initialize local Spark
    spark = init_local_spark()
    
    # Test with one table first (customer_transactions)
    test_cases = [
        {
            'name': 'customer_transactions',
            'query': 'SELECT * FROM customer_transactions LIMIT 20;',
            'schema': StructType([
                StructField("id", LongType(), True),
                StructField("customer_id", LongType(), True),
                StructField("transaction_date", TimestampType(), True),
                StructField("amount", DecimalType(10, 2), True),
                StructField("transaction_type", StringType(), True),
                StructField("product_category", StringType(), True),
                StructField("store_location", StringType(), True),
                StructField("payment_method", StringType(), True),
                StructField("created_at", TimestampType(), True),
                StructField("updated_at", TimestampType(), True)
            ])
        }
    ]
    
    for test in test_cases:
        print(f"\n📊 Processing: {test['name']}")
        
        # Extract from PostgreSQL
        pandas_df = extract_from_postgres(test['query'], test['name'])
        if pandas_df is None:
            continue
        
        # Convert to Spark DataFrame with proper type casting
        from pyspark.sql.functions import col
        
        # First create DataFrame without strict schema
        temp_df = spark.createDataFrame(pandas_df)
        
        # Then cast to proper types (especially decimals)
        spark_df = temp_df.select([
            col("id").cast("bigint"),
            col("customer_id").cast("bigint"), 
            col("transaction_date").cast("timestamp"),
            col("amount").cast("decimal(10,2)"),  # This fixes the decimal issue
            col("transaction_type").cast("string"),
            col("product_category").cast("string"),
            col("store_location").cast("string"),
            col("payment_method").cast("string"),
            col("created_at").cast("timestamp"),
            col("updated_at").cast("timestamp")
        ])
        
        # Check if table exists
        table_exists = False
        try:
            spark.sql(f"DESCRIBE TABLE glue.`{AWS_CONFIG['glue_database']}.{test['name']}`")
            table_exists = True
        except:
            pass
        
        # Create or append
        if table_exists:
            append_to_iceberg_table_local(spark, test['name'], spark_df)
        else:
            create_iceberg_table_local(spark, test['name'], spark_df)
        
        # Show results
        show_table_info(spark, test['name'])
    
    print("\n🎉 Local Spark Iceberg ETL Complete!")
    print("\nNext steps:")
    print("1. Check S3 iceberg warehouse bucket")
    print("2. Query with Athena: SELECT * FROM customer_transactions")
    print("3. Try time travel: SELECT * FROM customer_transactions FOR SYSTEM_TIME AS OF '2024-11-11 10:00:00'")
    
    # Stop Spark
    spark.stop()
    print("🛑 Spark session stopped")

if __name__ == '__main__':
    main()