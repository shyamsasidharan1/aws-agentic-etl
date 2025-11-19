# Database Setup

## Local Development with Docker

### Quick Start
```bash
# Start PostgreSQL and PgAdmin
docker-compose up -d

# Check if containers are running
docker-compose ps

# View logs
docker-compose logs postgres
```

### Access Points
- **PostgreSQL**: `localhost:5432`
  - Database: `agentic_etl`
  - Username: `postgres`
  - Password: `postgres123`

- **PgAdmin**: http://localhost:5050
  - Email: `admin@example.com`
  - Password: `admin123`

### Tables Created

#### Table A: `customer_transactions` (CDC Streaming Path)
- Real-time transaction data
- Configured for logical replication (CDC)
- Sample data: 14 transactions across 8 customers

#### Table B: `product_catalog` (NiFi Pull Path)
- Product master data
- Periodic batch updates
- Sample data: 10 products across various categories

#### Table C: `customer_profiles` (Airflow ETL Path)
- Customer master data for transformations
- Sample data: 8 customer profiles with different loyalty tiers

### PostgreSQL Configuration

The database is configured with:
- `wal_level=logical` (for CDC/Debezium)
- `max_wal_senders=10` (CDC connections)
- `max_replication_slots=10` (CDC slots)

### Clean Up
```bash
# Stop containers
docker-compose down

# Remove volumes (deletes data)
docker-compose down -v
```