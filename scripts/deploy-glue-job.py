#!/usr/bin/env python3
"""
Deploy Glue Job for Iceberg ETL
"""

import boto3
import json
from datetime import datetime

# Configuration
AWS_CONFIG = {
    'region': 'us-east-1',
    'account_id': '716747745782',  # Your account ID
    'script_bucket': 'aws-agentic-etl-dev-datalake-716747745782',
    'glue_role_arn': 'arn:aws:iam::716747745782:role/aws-agentic-etl-dev-glue-job-role',
    'rds_endpoint': 'aws-agentic-etl-dev-postgres.ckf6qg220g9z.us-east-1.rds.amazonaws.com',
    'rds_password': 'NewPassword123'
}

def upload_script_to_s3():
    """Upload Glue script to S3"""
    print("📦 Uploading Glue script to S3...")
    
    s3_client = boto3.client('s3', region_name=AWS_CONFIG['region'])
    
    try:
        # Upload script
        s3_client.upload_file(
            'glue-iceberg-etl.py',
            AWS_CONFIG['script_bucket'],
            'scripts/glue-iceberg-etl.py'
        )
        
        script_location = f"s3://{AWS_CONFIG['script_bucket']}/scripts/glue-iceberg-etl.py"
        print(f"✅ Script uploaded to: {script_location}")
        return script_location
        
    except Exception as e:
        print(f"❌ Error uploading script: {e}")
        return None

def create_glue_job(script_location):
    """Create AWS Glue job"""
    print("🔧 Creating AWS Glue job...")
    
    glue_client = boto3.client('glue', region_name=AWS_CONFIG['region'])
    
    job_name = 'aws-agentic-etl-iceberg-job'
    
    try:
        response = glue_client.create_job(
            Name=job_name,
            Role=AWS_CONFIG['glue_role_arn'],
            Command={
                'Name': 'glueetl',
                'ScriptLocation': script_location,
                'PythonVersion': '3'
            },
            DefaultArguments={
                '--job-language': 'python',
                '--job-bookmark-option': 'job-bookmark-disable',
                '--enable-metrics': '',
                '--enable-continuous-cloudwatch-log': 'true',
                '--enable-spark-ui': 'true',
                '--spark-event-logs-path': f's3://{AWS_CONFIG["script_bucket"]}/spark-logs/',
                '--conf': 'spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions',
                '--datalake-formats': 'iceberg',
                # Job parameters
                '--rds_endpoint': AWS_CONFIG['rds_endpoint'],
                '--rds_username': 'postgres',
                '--rds_password': AWS_CONFIG['rds_password'],
                '--rds_database': 'agentic_etl',
                '--iceberg_warehouse': 's3://aws-agentic-etl-dev-iceberg-716747745782/',
                '--glue_database': 'aws_agentic_etl_dev_catalog'
            },
            MaxRetries=0,
            Timeout=60,  # 1 hour timeout
            GlueVersion='4.0',  # Latest version with Iceberg support
            NumberOfWorkers=2,
            WorkerType='G.1X',
            Tags={
                'Project': 'aws-agentic-etl',
                'Environment': 'dev',
                'Purpose': 'iceberg-etl'
            }
        )
        
        print(f"✅ Glue job created: {job_name}")
        return job_name
        
    except glue_client.exceptions.AlreadyExistsException:
        print(f"ℹ️ Glue job {job_name} already exists")
        return job_name
    except Exception as e:
        print(f"❌ Error creating Glue job: {e}")
        return None

def run_glue_job(job_name):
    """Start Glue job execution"""
    print(f"🚀 Starting Glue job: {job_name}")
    
    glue_client = boto3.client('glue', region_name=AWS_CONFIG['region'])
    
    try:
        response = glue_client.start_job_run(
            JobName=job_name,
            Arguments={
                '--rds_endpoint': AWS_CONFIG['rds_endpoint'],
                '--rds_username': 'postgres',
                '--rds_password': AWS_CONFIG['rds_password'],
                '--rds_database': 'agentic_etl',
                '--iceberg_warehouse': 's3://aws-agentic-etl-dev-iceberg-716747745782/',
                '--glue_database': 'aws_agentic_etl_dev_catalog'
            }
        )
        
        job_run_id = response['JobRunId']
        print(f"✅ Job started with ID: {job_run_id}")
        
        # Monitor job status
        print("📊 Monitoring job status...")
        return monitor_job(job_name, job_run_id)
        
    except Exception as e:
        print(f"❌ Error starting job: {e}")
        return False

def monitor_job(job_name, job_run_id):
    """Monitor Glue job execution"""
    glue_client = boto3.client('glue', region_name=AWS_CONFIG['region'])
    
    import time
    
    while True:
        try:
            response = glue_client.get_job_run(
                JobName=job_name,
                RunId=job_run_id
            )
            
            job_run = response['JobRun']
            status = job_run['JobRunState']
            
            print(f"📈 Job status: {status}")
            
            if status == 'SUCCEEDED':
                print("🎉 Job completed successfully!")
                execution_time = job_run.get('ExecutionTime', 0)
                print(f"⏱️ Execution time: {execution_time} seconds")
                return True
            elif status in ['FAILED', 'ERROR', 'STOPPED']:
                print(f"❌ Job failed with status: {status}")
                error_string = job_run.get('ErrorString', 'No error details')
                print(f"Error: {error_string}")
                return False
            elif status in ['RUNNING', 'STARTING']:
                print("⏳ Job still running, waiting...")
                time.sleep(30)
            else:
                print(f"⚠️ Unknown status: {status}")
                time.sleep(30)
                
        except Exception as e:
            print(f"❌ Error monitoring job: {e}")
            return False

def main():
    """Main deployment process"""
    print("🚀 Deploying AWS Glue Iceberg ETL Job")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Check configuration
    if AWS_CONFIG['rds_password'] == 'YOUR_RDS_PASSWORD':
        print("⚠️ Please update RDS password in AWS_CONFIG")
        return
    
    # Upload script
    script_location = upload_script_to_s3()
    if not script_location:
        return
    
    # Create job
    job_name = create_glue_job(script_location)
    if not job_name:
        return
    
    # Auto-run the job
    print("\n🚀 Running the job automatically...")
    run_now = 'y'
    
    if run_now == 'y':
        success = run_glue_job(job_name)
        if success:
            print("\n🎉 Glue ETL Job completed successfully!")
            print("\nNext steps:")
            print("1. Check S3 iceberg warehouse bucket")
            print("2. Query with Athena")
            print("3. Check Glue job logs in CloudWatch")
    else:
        print(f"\n✅ Job created but not started: {job_name}")
        print(f"To run manually: aws glue start-job-run --job-name {job_name}")

if __name__ == '__main__':
    main()