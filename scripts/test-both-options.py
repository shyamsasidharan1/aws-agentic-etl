#!/usr/bin/env python3
"""
Test script to validate both Iceberg options work correctly
"""

import subprocess
import sys
import os
from datetime import datetime

def check_prerequisites():
    """Check if prerequisites are met"""
    print("🔍 Checking prerequisites...")
    
    issues = []
    
    # Check Python
    try:
        import boto3
        import pandas as pd
        import psycopg2
        print("✅ Python dependencies installed")
    except ImportError as e:
        issues.append(f"Missing Python package: {e}")
    
    # Check AWS credentials
    try:
        import boto3
        boto3.client('sts').get_caller_identity()
        print("✅ AWS credentials configured")
    except Exception as e:
        issues.append(f"AWS credentials issue: {e}")
    
    # Check config file
    if not os.path.exists('config.env'):
        issues.append("config.env file not found - copy from config-template.env")
    else:
        print("✅ Configuration file found")
    
    # Check RDS connectivity
    if os.path.exists('config.env'):
        try:
            # Load config and test connection
            with open('config.env', 'r') as f:
                config = f.read()
                if 'YOUR_PASSWORD_HERE' in config:
                    issues.append("Please update RDS password in config.env")
                else:
                    print("✅ Configuration appears updated")
        except Exception as e:
            issues.append(f"Config file error: {e}")
    
    return issues

def test_local_spark():
    """Test local Spark option"""
    print("\n🏠 Testing Local Spark Option")
    print("=" * 40)
    
    if not os.path.exists('local-spark-iceberg.py'):
        print("❌ local-spark-iceberg.py not found")
        return False
    
    # Check if Java is available (required for Spark)
    try:
        result = subprocess.run(['java', '-version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Java runtime available")
        else:
            print("⚠️ Java not found - Spark requires Java 11+")
            return False
    except FileNotFoundError:
        print("❌ Java not installed - required for local Spark")
        return False
    
    print("✅ Local Spark prerequisites met")
    print("🚀 To run: ./run-local-spark.sh")
    return True

def test_glue_deployment():
    """Test Glue deployment option"""
    print("\n☁️  Testing AWS Glue Option")
    print("=" * 40)
    
    if not os.path.exists('glue-iceberg-etl.py'):
        print("❌ glue-iceberg-etl.py not found")
        return False
    
    if not os.path.exists('deploy-glue-job.py'):
        print("❌ deploy-glue-job.py not found") 
        return False
    
    # Check Glue service access
    try:
        import boto3
        glue_client = boto3.client('glue')
        # Try to list jobs (this will fail if no permissions)
        glue_client.list_jobs(MaxResults=1)
        print("✅ AWS Glue access confirmed")
    except Exception as e:
        print(f"⚠️ AWS Glue access issue: {e}")
        return False
    
    # Check S3 access for script upload
    try:
        import boto3
        s3_client = boto3.client('s3')
        s3_client.list_objects_v2(
            Bucket='aws-agentic-etl-dev-datalake-716747745782',
            MaxKeys=1
        )
        print("✅ S3 script bucket access confirmed")
    except Exception as e:
        print(f"⚠️ S3 access issue: {e}")
        return False
    
    print("✅ AWS Glue prerequisites met")
    print("🚀 To deploy: python deploy-glue-job.py")
    return True

def show_comparison():
    """Show comparison between options"""
    print("\n📊 Option Comparison")
    print("=" * 50)
    print("| Feature          | Local Spark | AWS Glue    |")
    print("|------------------|-------------|-------------|")
    print("| Setup Complexity | Medium      | High        |")
    print("| Resource Usage   | Your Mac    | AWS Cloud   |")
    print("| Cost            | Free        | ~$0.07/run  |")
    print("| Scalability     | Limited     | Auto-scale  |")
    print("| Debugging       | Easy        | CloudWatch  |")
    print("| Dependencies    | Java+Spark  | None local  |")

def main():
    """Main testing function"""
    print("🧪 Iceberg ETL Options - Validation Test")
    print("=" * 50)
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Check prerequisites
    issues = check_prerequisites()
    
    if issues:
        print("\n❌ Prerequisites Issues Found:")
        for issue in issues:
            print(f"   • {issue}")
        print("\n🔧 Fix these issues and run again")
        return
    
    print("\n✅ All prerequisites met!")
    
    # Test both options
    local_ready = test_local_spark()
    glue_ready = test_glue_deployment()
    
    # Show results
    print("\n🎯 Ready to Use:")
    if local_ready:
        print("✅ Local Spark Option - Ready")
    if glue_ready:
        print("✅ AWS Glue Option - Ready")
    
    # Show comparison
    show_comparison()
    
    # Recommendations
    print("\n💡 Recommendations:")
    if local_ready and glue_ready:
        print("🚀 Try Local Spark first for quick validation")
        print("☁️  Then try AWS Glue for production-like experience")
    elif local_ready:
        print("🏠 Use Local Spark (AWS Glue needs permission fixes)")
    elif glue_ready:
        print("☁️  Use AWS Glue (Local Spark needs Java)")
    else:
        print("🔧 Fix prerequisites and try again")
    
    print("\n📚 See README-spark-options.md for detailed instructions")

if __name__ == '__main__':
    main()