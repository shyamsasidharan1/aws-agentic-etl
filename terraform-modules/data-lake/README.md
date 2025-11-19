# Data Lake Module

Creates S3 buckets, Glue Data Catalog, and Athena workgroup for the analytical data layer.

## Resources Created

### S3 Buckets
- **Data Lake**: Main storage for analytical data (Parquet, Iceberg)
- **Iceberg Warehouse**: Iceberg table metadata storage
- **Athena Results**: Query result storage

### AWS Glue
- **Data Catalog Database**: Central metadata repository
- **IAM Roles**: Glue job execution and data access roles
- **Policies**: Permissions for S3 and Glue operations

### Amazon Athena
- **Workgroup**: Query execution environment
- **Named Queries**: Sample queries for testing tables

## Security Features

- **Encryption**: All buckets encrypted with AES256
- **Versioning**: Enabled on all buckets
- **Public Access**: Blocked on all buckets
- **IAM**: Least-privilege access policies

## Deployment

```bash
cd terraform-modules/data-lake
terraform init
terraform plan
terraform apply
```

## Outputs

```bash
terraform output data_lake_bucket_name
terraform output glue_catalog_database_name
terraform output athena_workgroup_name
```

## Usage After Deployment

1. **S3 Data Lake**: Store analytical data in Parquet/Iceberg format
2. **Glue Catalog**: Register table schemas for discovery
3. **Athena**: Query data using SQL interface

## Cost Considerations

- **S3**: Pay for storage used (~$0.023/GB/month)
- **Glue**: Pay per DPU-hour for jobs
- **Athena**: Pay per TB scanned (~$5/TB)

## Integration

This module provides the foundation for:
- NiFi data ingestion → S3
- Airflow ETL jobs → S3/Glue
- CDC streams → S3 Iceberg tables
- Analytics queries via Athena