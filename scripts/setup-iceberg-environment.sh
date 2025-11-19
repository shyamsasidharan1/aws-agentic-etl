#!/bin/bash
# Setup script for Iceberg development environment

echo "🚀 Setting up Iceberg Data Lake environment..."

# Create local directory for Spark JARs
mkdir -p ./spark-jars

# Download required JAR files for Iceberg
echo "📦 Downloading Iceberg Spark runtime..."
curl -o ./spark-jars/iceberg-spark-runtime-3.4_2.12-1.4.2.jar \
  https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-spark-runtime-3.4_2.12/1.4.2/iceberg-spark-runtime-3.4_2.12-1.4.2.jar

echo "📦 Downloading AWS SDK bundle..."
curl -o ./spark-jars/aws-java-sdk-bundle-1.12.562.jar \
  https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.562/aws-java-sdk-bundle-1.12.562.jar

echo "📦 Downloading Hadoop AWS..."
curl -o ./spark-jars/hadoop-aws-3.3.4.jar \
  https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
pip install -r requirements-iceberg.txt

# Set environment variables
echo "🔧 Setting environment variables..."
export SPARK_LOCAL_IP=127.0.0.1
export PYSPARK_DRIVER_PYTHON=python3
export PYSPARK_PYTHON=python3

# Add JARs to Spark configuration
export SPARK_JARS="./spark-jars/iceberg-spark-runtime-3.4_2.12-1.4.2.jar,./spark-jars/aws-java-sdk-bundle-1.12.562.jar,./spark-jars/hadoop-aws-3.3.4.jar"

echo "✅ Iceberg environment setup complete!"
echo ""
echo "To run the Iceberg test:"
echo "1. Update your RDS password in test-iceberg-lake.py"
echo "2. Ensure AWS credentials are configured"
echo "3. Run: SPARK_JARS=\$SPARK_JARS python test-iceberg-lake.py"