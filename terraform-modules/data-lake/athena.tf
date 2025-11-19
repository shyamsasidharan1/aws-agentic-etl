# Athena Workgroup
resource "aws_athena_workgroup" "agentic_etl_workgroup" {
  name = "${var.project_name}-${var.environment}-workgroup"

  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true

    result_configuration {
      output_location = "s3://${aws_s3_bucket.athena_results.bucket}/query-results/"

      encryption_configuration {
        encryption_option = "SSE_S3"
      }
    }
  }

  tags = {
    Name        = "${var.project_name}-${var.environment}-workgroup"
    Project     = var.project_name
    Environment = var.environment
  }
}

# Named query for testing Iceberg tables
resource "aws_athena_named_query" "sample_customer_transactions" {
  name      = "sample-customer-transactions"
  database  = aws_glue_catalog_database.agentic_etl_db.name
  query     = "SELECT * FROM customer_transactions LIMIT 10;"
  workgroup = aws_athena_workgroup.agentic_etl_workgroup.id

  description = "Sample query for customer transactions Iceberg table"
}

resource "aws_athena_named_query" "sample_product_catalog" {
  name      = "sample-product-catalog"
  database  = aws_glue_catalog_database.agentic_etl_db.name
  query     = "SELECT category, COUNT(*) as product_count, AVG(price) as avg_price FROM product_catalog WHERE is_active = true GROUP BY category;"
  workgroup = aws_athena_workgroup.agentic_etl_workgroup.id

  description = "Sample analytics query for product catalog"
}

resource "aws_athena_named_query" "sample_customer_analytics" {
  name      = "sample-customer-analytics"
  database  = aws_glue_catalog_database.agentic_etl_db.name
  query     = "SELECT loyalty_tier, COUNT(*) as customer_count, AVG(total_lifetime_value) as avg_ltv FROM customer_profiles GROUP BY loyalty_tier ORDER BY avg_ltv DESC;"
  workgroup = aws_athena_workgroup.agentic_etl_workgroup.id

  description = "Customer analytics by loyalty tier"
}