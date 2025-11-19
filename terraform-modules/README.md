# Terraform Modules - AWS Agentic ETL Platform

Modular Terraform configurations for deploying components independently.

## Structure

```
terraform-modules/
├── rds/           # PostgreSQL RDS instance
├── data-lake/     # S3 buckets, Glue catalog, Athena
├── eks/           # EKS cluster for Kafka, NiFi, Airflow (future)
└── shared/        # Common variables and providers
```

## Usage

Each module can be deployed independently:

### 1. Deploy RDS PostgreSQL
```bash
cd terraform-modules/rds
terraform init
terraform plan
terraform apply
```

### 2. Deploy Data Lake (S3 + Glue + Athena)
```bash
cd terraform-modules/data-lake
terraform init
terraform plan
terraform apply
```

### 3. Deploy EKS Cluster (future)
```bash
cd terraform-modules/eks
terraform init
terraform plan
terraform apply
```

## Benefits

- **Independent deployment**: Deploy only what you need
- **Independent destruction**: `terraform destroy` in each module
- **Cost control**: Destroy expensive resources (like EKS) while keeping others
- **Easier troubleshooting**: Isolated state files
- **Parallel development**: Work on different modules simultaneously

## Dependencies

- **data-lake**: No dependencies (can be deployed first)
- **rds**: No dependencies (can be deployed first)  
- **eks**: No dependencies (can be deployed first)

## Variables

Each module has its own variables.tf file. Common variables:
- `aws_region` (default: us-east-1)
- `project_name` (default: aws-agentic-etl)
- `environment` (default: dev)

## Outputs

Each module outputs relevant information for integration with other components.

## Migration from Monolithic

If you have existing resources from the monolithic terraform setup, you can:

1. Import existing resources into the new modules
2. Or destroy existing and recreate with modules
3. Or gradually migrate resources

## Next Steps

1. Deploy data-lake module for S3/Glue foundation
2. Keep existing RDS or migrate to RDS module
3. Add EKS module when ready for container orchestration