# Spark Iceberg ETL Options

## Option A: Local Spark (Runs on Your Mac)

### What it does:
- Spark runs locally using your machine's CPU/memory
- Connects to AWS RDS and S3 over internet
- Creates Iceberg tables in AWS

### How to run:
```bash
cd scripts

# Update password in local-spark-iceberg.py
nano local-spark-iceberg.py  # Change YOUR_PASSWORD

# Run local Spark
chmod +x run-local-spark.sh
./run-local-spark.sh
```

### Pros:
- ✅ Quick setup
- ✅ Easy debugging
- ✅ No additional AWS costs
- ✅ Full control over execution

### Cons:
- ❌ Uses your machine resources
- ❌ Single point of failure
- ❌ Limited scalability
- ❌ Requires local Spark setup

---

## Option B: AWS Glue Jobs (Serverless)

### What it does:
- AWS runs Spark for you in the cloud
- Serverless - no infrastructure management
- Built-in Iceberg support
- Pay only when running

### How to deploy:
```bash
cd scripts

# Update RDS password in deploy-glue-job.py
nano deploy-glue-job.py  # Update AWS_CONFIG['rds_password']

# Deploy and run
python deploy-glue-job.py
```

### Pros:
- ✅ No local Spark needed
- ✅ Scales automatically
- ✅ Managed infrastructure
- ✅ Built-in monitoring
- ✅ Pay per use

### Cons:
- ❌ More complex setup
- ❌ Additional AWS costs (~$0.44/DPU-hour)
- ❌ Less control over execution
- ❌ Cold start delays

---

## Resource Requirements

### Local Spark:
```
Your Machine:
├── CPU: 2-4 cores used
├── Memory: 2-4 GB used
├── Network: Internet connection to AWS
└── Dependencies: Python + Spark JARs
```

### AWS Glue:
```
AWS Infrastructure:
├── Workers: 2 x G.1X (4 vCPU, 16 GB each)
├── Duration: ~5-10 minutes per run
├── Cost: ~$0.44/hour = ~$0.05 per run
└── Management: Fully managed by AWS
```

---

## When to Use Each

### Use Local Spark when:
- ✅ Learning/development
- ✅ Small data volumes
- ✅ Frequent iterations
- ✅ Cost optimization
- ✅ Full debugging control

### Use AWS Glue when:
- ✅ Production workloads
- ✅ Large data volumes
- ✅ Scheduled/automated jobs
- ✅ No local infrastructure
- ✅ Enterprise environments

---

## Cost Comparison

### Local Spark:
- **Infrastructure**: $0 (uses your machine)
- **AWS**: Only S3 storage (~$0.023/GB/month)
- **Total**: ~$1-5/month for small PoC

### AWS Glue:
- **Glue Jobs**: $0.44/DPU-hour (2 DPUs minimum)
- **Duration**: ~10 minutes = ~$0.07 per run
- **Daily runs**: ~$2/month
- **AWS**: Plus S3 storage costs

---

## Files Created

### Common:
- `glue-iceberg-etl.py` - Main ETL logic
- `README-spark-options.md` - This documentation

### Local Spark:
- `local-spark-iceberg.py` - Local version
- `run-local-spark.sh` - Run script

### AWS Glue:
- `deploy-glue-job.py` - Deployment script

---

## Quick Start Guide

### Try Local First:
```bash
# 1. Update password
nano local-spark-iceberg.py

# 2. Run
./run-local-spark.sh

# 3. Check results in AWS Console
```

### Then Deploy to Glue:
```bash
# 1. Update password  
nano deploy-glue-job.py

# 2. Deploy
python deploy-glue-job.py

# 3. Monitor in Glue Console
```

## Troubleshooting

### Local Spark Issues:
- **Java not found**: Install Java 11+
- **Memory errors**: Increase Spark memory config
- **AWS permissions**: Check AWS credentials

### Glue Job Issues:
- **Role permissions**: Check Glue service role
- **Script errors**: View CloudWatch logs
- **RDS connection**: Check security groups