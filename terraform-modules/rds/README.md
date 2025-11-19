# RDS PostgreSQL Module

Creates PostgreSQL RDS instance for operational database with CDC-ready configuration.

## Resources Created

### RDS Instance
- **PostgreSQL 15.7**: Latest stable version
- **db.t3.micro**: Free tier eligible instance
- **20GB storage**: With auto-scaling to 100GB
- **7-day backups**: Automated daily backups

### Security
- **Security Group**: Allows PostgreSQL access from VPC
- **Encryption**: Storage encryption enabled
- **CloudWatch Logs**: PostgreSQL logs exported

### Networking
- **Subnet Group**: Uses default VPC subnets
- **Multi-AZ**: Single AZ for cost savings (can be enabled)

## CDC Configuration

The instance is configured for Change Data Capture:
- WAL level set to logical
- Max WAL senders: 10
- Max replication slots: 10

## Deployment

```bash
cd terraform-modules/rds
terraform init
terraform plan
terraform apply
```

## Outputs

```bash
terraform output rds_endpoint
terraform output database_name
terraform output -raw database_password
```

## Post-Deployment Setup

1. **Connect to RDS**:
   ```bash
   psql -h <RDS_ENDPOINT> -p 5432 -U postgres -d agentic_etl
   ```

2. **Create tables**:
   ```sql
   \i /path/to/aws-rds-setup.sql
   \i /path/to/aws-rds-sample-data.sql
   ```

## Cost

- **db.t3.micro**: ~$12.50/month (Free tier: 750 hours/month for 12 months)
- **Storage**: ~$2.30/month for 20GB
- **Backups**: Free for 7 days

## Security Group Updates

For external access, update security group:
```bash
aws ec2 authorize-security-group-ingress \
  --group-id <SECURITY_GROUP_ID> \
  --protocol tcp \
  --port 5432 \
  --cidr YOUR_IP/32
```

## Integration

This RDS instance serves as the source for:
- **CDC Streaming**: Debezium captures changes from customer_transactions
- **NiFi Batch**: Periodic pulls from product_catalog  
- **Airflow ETL**: Transformations on customer_profiles