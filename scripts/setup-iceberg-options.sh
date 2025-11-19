#!/bin/bash
# Setup script for both Iceberg options

echo "🚀 Setting up Iceberg ETL Options"
echo "=================================="

# Make scripts executable
chmod +x run-local-spark.sh

# Install common dependencies
echo "📦 Installing common Python dependencies..."
pip install boto3 psycopg2-binary pandas

# Create config template
echo "📝 Creating configuration template..."
cat > config-template.env << EOF
# Configuration Template
# Copy this to config.env and update with your values

# RDS Configuration
RDS_ENDPOINT=aws-agentic-etl-dev-postgres.ckf6qg220g9z.us-east-1.rds.amazonaws.com
RDS_PASSWORD=YOUR_PASSWORD_HERE

# AWS Configuration  
AWS_REGION=us-east-1
ICEBERG_WAREHOUSE=s3://aws-agentic-etl-dev-iceberg-716747745782/
GLUE_DATABASE=aws-agentic-etl_dev_catalog
DATA_LAKE_BUCKET=aws-agentic-etl-dev-datalake-716747745782
EOF

echo ""
echo "✅ Setup Complete!"
echo ""
echo "🎯 Next Steps:"
echo "1. Copy config template: cp config-template.env config.env"
echo "2. Edit config.env with your RDS password"
echo "3. Choose your option:"
echo ""
echo "   Option A (Local Spark):"
echo "   └── ./run-local-spark.sh"
echo ""
echo "   Option B (AWS Glue):" 
echo "   └── python deploy-glue-job.py"
echo ""
echo "📚 Read README-spark-options.md for details"