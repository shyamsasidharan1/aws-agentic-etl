#!/bin/bash
# Run Local Spark Iceberg ETL

echo "🚀 Starting Local Spark Iceberg ETL..."

# Set up environment
export PYSPARK_PYTHON=python3
export PYSPARK_DRIVER_PYTHON=python3
export SPARK_LOCAL_IP=127.0.0.1

# Install dependencies if needed
echo "📦 Installing Python dependencies..."
pip3 install -q pyspark==3.4.0 pandas psycopg2-binary boto3

# Update RDS password prompt
echo "⚠️  Don't forget to update YOUR_PASSWORD in local-spark-iceberg.py"

# Run the script
echo "🏃 Running Local Spark ETL..."
python3 local-spark-iceberg.py

echo "✅ Local Spark ETL Complete!"