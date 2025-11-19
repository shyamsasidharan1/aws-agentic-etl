output "rds_endpoint" {
  description = "RDS instance endpoint"
  value       = aws_db_instance.postgresql.endpoint
}

output "rds_port" {
  description = "RDS instance port"
  value       = aws_db_instance.postgresql.port
}

output "database_name" {
  description = "Database name"
  value       = aws_db_instance.postgresql.db_name
}

output "database_username" {
  description = "Database master username"
  value       = aws_db_instance.postgresql.username
}

output "database_password" {
  description = "Database master password"
  value       = random_password.db_password.result
  sensitive   = true
}

output "rds_security_group_id" {
  description = "Security group ID for RDS"
  value       = aws_security_group.rds.id
}

# S3 Outputs
output "data_lake_bucket_name" {
  description = "Name of the data lake S3 bucket"
  value       = aws_s3_bucket.data_lake.id
}

output "iceberg_warehouse_bucket_name" {
  description = "Name of the Iceberg warehouse S3 bucket"
  value       = aws_s3_bucket.iceberg_warehouse.id
}

output "athena_results_bucket_name" {
  description = "Name of the Athena results S3 bucket"
  value       = aws_s3_bucket.athena_results.id
}

# Glue Outputs
output "glue_catalog_database_name" {
  description = "Name of the Glue catalog database"
  value       = aws_glue_catalog_database.agentic_etl_db.name
}

output "glue_job_role_arn" {
  description = "ARN of the Glue job execution role"
  value       = aws_iam_role.glue_job_role.arn
}

output "data_access_role_arn" {
  description = "ARN of the data access role for applications"
  value       = aws_iam_role.data_access_role.arn
}

# Athena Outputs
output "athena_workgroup_name" {
  description = "Name of the Athena workgroup"
  value       = aws_athena_workgroup.agentic_etl_workgroup.name
}

output "data_lake_s3_path" {
  description = "S3 path for data lake storage"
  value       = "s3://${aws_s3_bucket.data_lake.id}/"
}

output "iceberg_warehouse_s3_path" {
  description = "S3 path for Iceberg warehouse"
  value       = "s3://${aws_s3_bucket.iceberg_warehouse.id}/"
}