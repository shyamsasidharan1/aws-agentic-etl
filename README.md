# AWS Agentic ETL Platform

A comprehensive end-to-end data platform on AWS featuring PostgreSQL, S3/Iceberg data lake, and multi-pattern data ingestion with agentic ETL capabilities.

## Architecture Overview

### Core Components
- **PostgreSQL RDS**: Operational database with three tables (A, B, C)
- **S3 + Iceberg**: Analytical data lake
- **AWS Glue**: Data catalog and schema registry
- **Amazon Athena**: Query engine for analytical workloads
- **EKS Cluster**: Container orchestration for:
  - Kafka (streaming events)
  - Debezium (CDC capture)
  - Apache NiFi (data flow orchestration)
  - Apache Airflow (workflow orchestration)

### Data Ingestion Patterns

#### 1. CDC Streaming Path (Table A)
```
Postgres Table A → Debezium → Kafka → NiFi → S3/Iceberg → Glue Catalog → Athena
```
Real-time change data capture for transactional data.

#### 2. NiFi Pull Path (Table B)
```
Postgres Table B ← NiFi (periodic pull) → S3/Iceberg → Glue Catalog → Athena
```
Batch ingestion with configurable schedules.

#### 3. Airflow ETL Path (Table C)
```
Postgres Table C → Airflow ETL → Transform → S3/Iceberg → Glue Catalog → Athena
```
Complex ETL workflows with data transformations.

### Agentic ETL Features
- LLM-powered transformation suggestions
- Automated schema evolution handling
- Intelligent data catalog enrichment
- AI-assisted data quality validation

## Project Structure

```
aws-agentic-etl/
├── README.md
├── terraform/                 # Infrastructure as Code
├── kubernetes/               # EKS manifests for Kafka, NiFi, Airflow
├── database/                 # PostgreSQL schemas and sample data
├── nifi/                     # NiFi flow definitions
├── airflow/                  # Airflow DAGs and plugins
├── agents/                   # Agentic ETL components
├── ci-cd/                    # CI/CD pipeline definitions
├── monitoring/               # Observability configurations
├── docs/                     # Architecture and operational docs
└── scripts/                  # Deployment and utility scripts
```

## Quick Start

1. **Prerequisites**
   - AWS CLI configured
   - Terraform installed
   - kubectl installed
   - Docker installed

2. **Deploy Infrastructure**
   ```bash
   cd terraform
   terraform init
   terraform plan
   terraform apply
   ```

3. **Deploy EKS Components**
   ```bash
   cd kubernetes
   kubectl apply -f .
   ```

4. **Initialize Database**
   ```bash
   cd database
   ./setup-tables.sh
   ```

## Development Workflow

- Infrastructure changes: Terraform
- Application code: Standard CI/CD via GitHub Actions
- Data pipeline updates: Version-controlled NiFi flows and Airflow DAGs

## Architecture Principles

- **Cloud-Native**: Leverage AWS managed services
- **Infrastructure as Code**: Everything version controlled
- **Observability First**: Comprehensive logging and monitoring
- **Schema Evolution**: Handle data changes gracefully
- **Agentic Enhancement**: AI-powered data operations

## License

MIT License - See LICENSE file for details.