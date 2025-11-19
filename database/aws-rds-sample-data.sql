-- Sample data for RDS PostgreSQL
-- Inserts test data for all three tables

-- Insert sample customer profiles (Table C - Airflow ETL target)
INSERT INTO customer_profiles (first_name, last_name, email, phone, date_of_birth, preferred_store, loyalty_tier, total_lifetime_value, marketing_opt_in) VALUES
('John', 'Smith', 'john.smith@email.com', '+1-555-0101', '1985-03-15', 'Downtown Seattle', 'gold', 2350.75, true),
('Sarah', 'Johnson', 'sarah.j@email.com', '+1-555-0102', '1990-07-22', 'Mall of America', 'silver', 1850.50, true),
('Michael', 'Brown', 'michael.brown@email.com', '+1-555-0103', '1978-11-08', 'Times Square NYC', 'platinum', 5420.25, false),
('Emily', 'Davis', 'emily.davis@email.com', '+1-555-0104', '1992-05-30', 'Beverly Hills', 'bronze', 650.00, true),
('David', 'Wilson', 'david.wilson@email.com', '+1-555-0105', '1983-09-14', 'Michigan Ave Chicago', 'gold', 3200.80, true),
('Lisa', 'Miller', 'lisa.miller@email.com', '+1-555-0106', '1987-12-03', 'South Beach Miami', 'silver', 1920.40, false),
('James', 'Taylor', 'james.taylor@email.com', '+1-555-0107', '1975-04-18', 'Downtown LA', 'platinum', 7850.90, true),
('Jennifer', 'Anderson', 'jennifer.anderson@email.com', '+1-555-0108', '1994-08-25', 'Pike Place Seattle', 'bronze', 480.25, true);

-- Insert sample product catalog (Table B - NiFi Pull target)
INSERT INTO product_catalog (product_name, category, brand, price, cost, inventory_count, supplier_id, product_description, is_active) VALUES
('Wireless Bluetooth Headphones', 'Electronics', 'TechBrand', 159.99, 80.00, 50, 101, 'Premium wireless headphones with noise cancellation', true),
('Organic Cotton T-Shirt', 'Clothing', 'EcoWear', 29.99, 12.50, 200, 102, 'Comfortable organic cotton t-shirt in various colors', true),
('Stainless Steel Water Bottle', 'Home & Garden', 'HydroLife', 24.99, 8.75, 150, 103, 'Insulated water bottle keeps drinks cold for 24 hours', true),
('Yoga Mat', 'Sports & Fitness', 'ZenFlow', 39.99, 18.00, 75, 104, 'Non-slip yoga mat perfect for all skill levels', true),
('Coffee Bean Grinder', 'Kitchen', 'BrewMaster', 89.99, 45.00, 30, 105, 'Burr grinder for perfect coffee grounds every time', true),
('Running Shoes', 'Sports & Fitness', 'SpeedRunner', 129.99, 65.00, 100, 106, 'Lightweight running shoes with advanced cushioning', true),
('Wireless Phone Charger', 'Electronics', 'TechBrand', 49.99, 22.50, 80, 101, 'Fast wireless charging pad compatible with all devices', true),
('Ceramic Plant Pot', 'Home & Garden', 'GreenThumb', 19.99, 7.25, 120, 107, 'Decorative ceramic pot perfect for indoor plants', true),
('Protein Powder', 'Health & Wellness', 'FitLife', 54.99, 28.00, 60, 108, 'Premium whey protein powder for muscle building', true),
('Bluetooth Speaker', 'Electronics', 'SoundWave', 79.99, 35.50, 40, 109, 'Portable speaker with 360-degree sound technology', true);

-- Insert sample customer transactions (Table A - CDC Streaming target)
INSERT INTO customer_transactions (customer_id, amount, transaction_type, product_category, store_location, payment_method) VALUES
(1, 159.99, 'purchase', 'Electronics', 'Downtown Seattle', 'credit_card'),
(1, 29.99, 'purchase', 'Clothing', 'Downtown Seattle', 'credit_card'),
(2, 24.99, 'purchase', 'Home & Garden', 'Mall of America', 'debit_card'),
(3, 89.99, 'purchase', 'Kitchen', 'Times Square NYC', 'credit_card'),
(3, 129.99, 'purchase', 'Sports & Fitness', 'Times Square NYC', 'credit_card'),
(4, 39.99, 'purchase', 'Sports & Fitness', 'Beverly Hills', 'paypal'),
(5, 49.99, 'purchase', 'Electronics', 'Michigan Ave Chicago', 'credit_card'),
(5, 19.99, 'purchase', 'Home & Garden', 'Michigan Ave Chicago', 'credit_card'),
(6, 54.99, 'purchase', 'Health & Wellness', 'South Beach Miami', 'debit_card'),
(7, 79.99, 'purchase', 'Electronics', 'Downtown LA', 'credit_card'),
(7, 159.99, 'purchase', 'Electronics', 'Downtown LA', 'credit_card'),
(8, 29.99, 'purchase', 'Clothing', 'Pike Place Seattle', 'cash'),
(1, 29.99, 'refund', 'Clothing', 'Downtown Seattle', 'credit_card'),
(3, 10.00, 'adjustment', 'Kitchen', 'Times Square NYC', 'store_credit');

-- Update last_purchase_date for customers based on transactions
UPDATE customer_profiles 
SET last_purchase_date = (
    SELECT MAX(transaction_date) 
    FROM customer_transactions 
    WHERE customer_transactions.customer_id = customer_profiles.customer_id
    AND transaction_type = 'purchase'
);

-- Display confirmation
\echo 'Sample data inserted successfully!'
SELECT 'customer_profiles' as table_name, COUNT(*) as record_count FROM customer_profiles
UNION ALL
SELECT 'product_catalog', COUNT(*) FROM product_catalog  
UNION ALL
SELECT 'customer_transactions', COUNT(*) FROM customer_transactions;