#!/usr/bin/env python3
"""
Iceberg Data Lake ETL Test Script
Extracts data from PostgreSQL RDS and creates Iceberg tables in S3
"""

import pandas as pd
import psycopg2
import boto3
from pyspark.sql import SparkSession
from pyspark.sql.types import *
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

AWS_CONFIG = {
    'region': 'us-east-1',
    'iceberg_warehouse': 's3://aws-agentic-etl-dev-iceberg-716747745782/',
    'glue_database': 'aws-agentic-etl_dev_catalog',
    'data_lake_bucket': 'aws-agentic-etl-dev-datalake-716747745782'
}

def init_spark_session():
    """Initialize Spark session with Iceberg support"""
    print("🔧 Initializing Spark with Iceberg support...")
    
    # Configure Spark for Iceberg and AWS
    spark = SparkSession.builder \
        .appName("IcebergDataLakeTest") \
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions") \
        .config("spark.sql.catalog.glue", "org.apache.iceberg.spark.SparkCatalog") \
        .config("spark.sql.catalog.glue.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog") \
        .config("spark.sql.catalog.glue.warehouse", AWS_CONFIG['iceberg_warehouse']) \
        .config("spark.sql.catalog.glue.io-impl", "org.apache.iceberg.aws.s3.S3FileIO") \
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
        .config("spark.sql.catalog.glue.glue.skip-name-validation", "true") \
        .getOrCreate()
    
    print("✅ Spark session initialized")
    return spark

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

def create_iceberg_table(spark, table_name, spark_df, location):
    """Create Iceberg table in Glue catalog"""
    print(f"🔄 Creating Iceberg table: {table_name}")
    
    try:
        # Check if table already exists
        try:
            existing = spark.sql(f"DESCRIBE TABLE glue.{AWS_CONFIG['glue_database']}.{table_name}")
            print(f"ℹ️  Table {table_name} already exists, will append data")
            return True
        except:
            pass  # Table doesn't exist, will create
        
        # Create Iceberg table
        spark_df.writeTo(f"glue.{AWS_CONFIG['glue_database']}.{table_name}") \
            .option("path", location) \
            .tableProperty("format-version", "2") \
            .tableProperty("write.parquet.compression-codec", "snappy") \
            .create()
        
        print(f"✅ Created Iceberg table: {table_name}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating Iceberg table {table_name}: {e}")
        return False

def append_to_iceberg_table(spark, table_name, spark_df):
    """Append data to existing Iceberg table"""
    print(f"🔄 Appending data to Iceberg table: {table_name}")
    
    try:
        # Append data using Iceberg ACID transaction
        spark_df.writeTo(f"glue.{AWS_CONFIG['glue_database']}.{table_name}") \
            .append()
        
        print(f"✅ Appended data to {table_name}")
        return True
        
    except Exception as e:
        print(f"❌ Error appending to {table_name}: {e}")
        return False

def get_spark_schema(table_name):
    """Get Spark schema for each table"""
    schemas = {
        'customer_transactions': StructType([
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
        ]),
        'product_catalog': StructType([
            StructField("product_id", LongType(), True),
            StructField("product_name", StringType(), True),
            StructField("category", StringType(), True),
            StructField("brand", StringType(), True),
            StructField("price", DecimalType(10, 2), True),
            StructField("cost", DecimalType(10, 2), True),
            StructField("inventory_count", LongType(), True),
            StructField("supplier_id", LongType(), True),
            StructField("product_description", StringType(), True),
            StructField("is_active", BooleanType(), True),
            StructField("created_at", TimestampType(), True),
            StructField("last_updated", TimestampType(), True)
        ]),
        'customer_profiles': StructType([
            StructField("customer_id", LongType(), True),
            StructField("first_name", StringType(), True),
            StructField("last_name", StringType(), True),
            StructField("email", StringType(), True),
            StructField("phone", StringType(), True),
            StructField("date_of_birth", DateType(), True),
            StructField("registration_date", TimestampType(), True),
            StructField("preferred_store", StringType(), True),
            StructField("loyalty_tier", StringType(), True),
            StructField("total_lifetime_value", DecimalType(12, 2), True),
            StructField("last_purchase_date", TimestampType(), True),
            StructField("marketing_opt_in", BooleanType(), True),
            StructField("created_at", TimestampType(), True),
            StructField("updated_at", TimestampType(), True)
        ])
    }
    return schemas.get(table_name)

def test_iceberg_features(spark, table_name):
    """Test Iceberg-specific features"""
    print(f"🧪 Testing Iceberg features for {table_name}")
    
    try:
        # Show table metadata
        print("📊 Table Snapshots:")
        snapshots = spark.sql(f"SELECT * FROM glue.{AWS_CONFIG['glue_database']}.{table_name}.snapshots")
        snapshots.show()
        
        # Show table files
        print("📁 Table Files:")
        files = spark.sql(f"SELECT * FROM glue.{AWS_CONFIG['glue_database']}.{table_name}.files")
        files.show()
        
        # Show current data
        print("📈 Current Data:")
        current_data = spark.sql(f"SELECT * FROM glue.{AWS_CONFIG['glue_database']}.{table_name} LIMIT 5")
        current_data.show()
        
    except Exception as e:
        print(f"⚠️  Could not show Iceberg metadata: {e}")

def main():
    """Main Iceberg ETL process"""
    print("🚀 Starting Iceberg Data Lake ETL Test")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Initialize Spark
    spark = init_spark_session()
    
    # Test cases for Iceberg tables
    test_cases = [
        {
            'name': 'customer_transactions',
            'query': 'SELECT * FROM customer_transactions LIMIT 50;',
            'location': f"{AWS_CONFIG['iceberg_warehouse']}customer_transactions"
        },
        {
            'name': 'product_catalog',
            'query': 'SELECT * FROM product_catalog LIMIT 50;',
            'location': f"{AWS_CONFIG['iceberg_warehouse']}product_catalog"
        },
        {
            'name': 'customer_profiles',
            'query': 'SELECT * FROM customer_profiles LIMIT 50;',
            'location': f"{AWS_CONFIG['iceberg_warehouse']}customer_profiles"
        }
    ]
    
    # Process each table
    for test in test_cases:
        print(f"\n📊 Processing Iceberg table: {test['name']}")
        
        # Extract from PostgreSQL
        pandas_df = extract_from_postgres(test['query'], test['name'])
        if pandas_df is None:
            continue
        
        # Convert to Spark DataFrame with proper schema
        schema = get_spark_schema(test['name'])
        spark_df = spark.createDataFrame(pandas_df, schema=schema)
        
        # Create or append to Iceberg table
        table_exists = False
        try:
            spark.sql(f"DESCRIBE TABLE glue.{AWS_CONFIG['glue_database']}.{test['name']}")
            table_exists = True
        except:
            pass
        
        if table_exists:
            append_to_iceberg_table(spark, test['name'], spark_df)
        else:
            create_iceberg_table(spark, test['name'], spark_df, test['location'])
        
        # Test Iceberg features
        test_iceberg_features(spark, test['name'])
    
    # Demonstrate Iceberg capabilities
    print("\n🎯 Iceberg Table Capabilities:")
    print("1. Time Travel: Query data as of specific timestamp")
    print("2. Schema Evolution: Add/modify columns without breaking queries") 
    print("3. ACID Transactions: Concurrent reads/writes are safe")
    print("4. Partition Management: Automatic partition pruning")
    
    print("\n🎉 Iceberg Data Lake ETL Test Complete!")
    print("\nNext steps:")
    print("1. Check S3 iceberg warehouse bucket for table metadata and data")
    print("2. Check Glue Data Catalog for Iceberg table definitions")
    print("3. Query Iceberg tables with Athena using time travel syntax")
    print("4. Test schema evolution by adding new columns")
    
    # Stop Spark session
    spark.stop()

if __name__ == '__main__':
    main()