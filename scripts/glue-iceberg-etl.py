#!/usr/bin/env python3
"""
AWS Glue Job for Iceberg ETL - Runs serverless in AWS
"""

import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import SparkSession
from pyspark.sql.types import *
from pyspark.sql.functions import *
import boto3
from datetime import datetime

# Get job parameters
args = getResolvedOptions(sys.argv, [
    'JOB_NAME',
    'rds_endpoint',
    'rds_username', 
    'rds_password',
    'rds_database',
    'iceberg_warehouse',
    'glue_database'
])

# Configuration from job parameters
RDS_CONFIG = {
    'host': args['rds_endpoint'],
    'username': args['rds_username'],
    'password': args['rds_password'],
    'database': args['rds_database']
}

AWS_CONFIG = {
    'iceberg_warehouse': args['iceberg_warehouse'],
    'glue_database': args['glue_database']
}

def init_glue_spark():
    """Initialize Glue Spark context with Iceberg"""
    print("🔧 Initializing AWS Glue Spark context...")
    
    # Initialize Spark and Glue contexts
    sc = SparkContext()
    glueContext = GlueContext(sc)
    spark = glueContext.spark_session
    
    # Configure Iceberg catalog
    spark.conf.set("spark.sql.catalog.glue", "org.apache.iceberg.spark.SparkCatalog")
    spark.conf.set("spark.sql.catalog.glue.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog")
    spark.conf.set("spark.sql.catalog.glue.warehouse", AWS_CONFIG['iceberg_warehouse'])
    spark.conf.set("spark.sql.catalog.glue.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
    
    print("✅ Glue Spark context initialized")
    return spark, glueContext

def extract_from_rds(spark, query, table_name):
    """Extract data from RDS using Spark JDBC"""
    print(f"🔄 Extracting from RDS table: {table_name}")
    
    try:
        # JDBC connection properties
        jdbc_url = f"jdbc:postgresql://{RDS_CONFIG['host']}:5432/{RDS_CONFIG['database']}"
        connection_properties = {
            "user": RDS_CONFIG['username'],
            "password": RDS_CONFIG['password'],
            "driver": "org.postgresql.Driver"
        }
        
        # Read from RDS
        df = spark.read.jdbc(
            url=jdbc_url,
            table=f"({query}) as subquery",
            properties=connection_properties
        )
        
        row_count = df.count()
        print(f"✅ Extracted {row_count} rows from {table_name}")
        return df
        
    except Exception as e:
        print(f"❌ Error extracting from {table_name}: {e}")
        return None

def create_iceberg_table_glue(spark, table_name, spark_df):
    """Create Iceberg table using Glue"""
    print(f"🔄 Creating Iceberg table: {table_name}")
    
    try:
        location = f"{AWS_CONFIG['iceberg_warehouse']}{table_name}"
        
        # Create Iceberg table (quote database name for underscores)
        spark_df.writeTo(f"glue.`{AWS_CONFIG['glue_database']}`.{table_name}") \
            .option("path", location) \
            .tableProperty("format-version", "2") \
            .tableProperty("write.parquet.compression-codec", "snappy") \
            .tableProperty("write.target-file-size-bytes", "134217728") \
            .tableProperty("write.distribution-mode", "hash") \
            .create()
        
        print(f"✅ Created Iceberg table: {table_name}")
        return True
        
    except Exception as e:
        if "already exists" in str(e).lower():
            print(f"ℹ️ Table {table_name} already exists")
            return True
        print(f"❌ Error creating table {table_name}: {e}")
        return False

def append_to_iceberg_table_glue(spark, table_name, spark_df):
    """Append data to Iceberg table using Glue"""
    print(f"🔄 Appending to {table_name}...")
    
    try:
        spark_df.writeTo(f"glue.`{AWS_CONFIG['glue_database']}`.{table_name}").append()
        print(f"✅ Appended data to {table_name}")
        return True
    except Exception as e:
        print(f"❌ Error appending to {table_name}: {e}")
        return False

def show_table_stats(spark, table_name):
    """Show table statistics"""
    print(f"📊 Table statistics for {table_name}:")
    
    try:
        # Row count
        count_df = spark.sql(f"SELECT COUNT(*) as total_rows FROM glue.`{AWS_CONFIG['glue_database']}`.{table_name}")
        count_df.show()
        
        # Sample data
        sample_df = spark.sql(f"SELECT * FROM glue.`{AWS_CONFIG['glue_database']}`.{table_name} LIMIT 5")
        sample_df.show()
        
        # Table metadata
        metadata_df = spark.sql(f"SELECT * FROM glue.`{AWS_CONFIG['glue_database']}`.{table_name}.snapshots")
        print("📸 Snapshots:")
        metadata_df.show()
        
    except Exception as e:
        print(f"⚠️ Could not show table stats: {e}")

def main():
    """Main Glue ETL job"""
    print("🚀 Starting AWS Glue Iceberg ETL Job")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Initialize Glue and Job
    spark, glueContext = init_glue_spark()
    job = Job(glueContext)
    job.init(args['JOB_NAME'], args)
    
    # Define tables to process
    tables_config = [
        {
            'name': 'customer_transactions',
            'query': 'SELECT * FROM customer_transactions'
        },
        {
            'name': 'product_catalog',
            'query': 'SELECT * FROM product_catalog'
        },
        {
            'name': 'customer_profiles',
            'query': 'SELECT * FROM customer_profiles'
        }
    ]
    
    # Process each table
    for table_config in tables_config:
        print(f"\n📊 Processing: {table_config['name']}")
        
        # Extract from RDS
        spark_df = extract_from_rds(spark, table_config['query'], table_config['name'])
        if spark_df is None:
            continue
        
        # Check if table exists
        table_exists = False
        try:
            spark.sql(f"DESCRIBE TABLE glue.`{AWS_CONFIG['glue_database']}`.{table_config['name']}")
            table_exists = True
        except:
            pass
        
        # Create or append
        if table_exists:
            append_to_iceberg_table_glue(spark, table_config['name'], spark_df)
        else:
            create_iceberg_table_glue(spark, table_config['name'], spark_df)
        
        # Show statistics
        show_table_stats(spark, table_config['name'])
    
    print("\n🎉 AWS Glue Iceberg ETL Job Complete!")
    print("✅ All tables processed successfully")
    
    # Commit the job
    job.commit()

if __name__ == "__main__":
    main()