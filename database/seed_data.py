import sqlite3
import os
import random
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker
fake = Faker('en_IN')

DB_PATH = 'database/company.db'

CITIES = ['Delhi', 'Mumbai', 'Bengaluru', 'Hyderabad', 'Pune', 'Chennai', 'Kolkata', 'Noida', 'Jaipur', 'Gurugram']
REGIONS = {
    'Delhi': 'North', 'Mumbai': 'West', 'Bengaluru': 'South', 'Hyderabad': 'South', 
    'Pune': 'West', 'Chennai': 'South', 'Kolkata': 'East', 'Noida': 'North', 
    'Jaipur': 'North', 'Gurugram': 'North'
}
CATEGORIES = ['Electronics', 'Home Decor', 'Fashion', 'Health & Beauty', 'Kitchen Appliances']
SALES_REPS = [fake.name() for _ in range(10)]

def seed_database():
    """Seeds the database with realistic Indian business data."""
    if not os.path.exists('database'):
        os.makedirs('database')
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        city TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        total_amount REAL,
        region TEXT,
        city TEXT,
        sale_date DATE,
        sales_rep TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')
    
    # Insert Products
    products_data = []
    product_names = [
        ('Smartphone X', 'Electronics', 45000),
        ('Laptop Pro', 'Electronics', 85000),
        ('Wireless Headphones', 'Electronics', 5000),
        ('Smart Watch', 'Electronics', 12000),
        ('Designer Vase', 'Home Decor', 2500),
        ('Cotton Bedspread', 'Home Decor', 3500),
        ('Wall Clock', 'Home Decor', 1500),
        ('Silk Saree', 'Fashion', 8000),
        ('Leather Jacket', 'Fashion', 12000),
        ('Running Shoes', 'Fashion', 4000),
        ('Face Serum', 'Health & Beauty', 2000),
        ('Hair Dryer', 'Health & Beauty', 3000),
        ('Yoga Mat', 'Health & Beauty', 1200),
        ('Air Fryer', 'Kitchen Appliances', 7000),
        ('Mixer Grinder', 'Kitchen Appliances', 4500),
        ('Coffee Maker', 'Kitchen Appliances', 6000)
    ]
    
    cursor.executemany('INSERT INTO products (product_name, category, price) VALUES (?, ?, ?)', product_names)
    product_ids = [row[0] for row in cursor.execute('SELECT id FROM products').fetchall()]
    product_prices = {row[0]: row[1] for row in cursor.execute('SELECT id, price FROM products').fetchall()}

    # Insert Customers
    customers_data = []
    for _ in range(100):
        city = random.choice(CITIES)
        customers_data.append((fake.name(), city, fake.email()))
        
    cursor.executemany('INSERT INTO customers (name, city, email) VALUES (?, ?, ?)', customers_data)
    customer_ids = [row[0] for row in cursor.execute('SELECT id FROM customers').fetchall()]
    customer_cities = {row[0]: row[1] for row in cursor.execute('SELECT id, city FROM customers').fetchall()}

    # Insert Sales (500+ records)
    sales_data = []
    start_date = datetime.now() - timedelta(days=365)
    
    for _ in range(600):
        customer_id = random.choice(customer_ids)
        product_id = random.choice(product_ids)
        quantity = random.randint(1, 5)
        price = product_prices[product_id]
        total_amount = quantity * price
        city = customer_cities[customer_id]
        region = REGIONS[city]
        sale_date = (start_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
        sales_rep = random.choice(SALES_REPS)
        
        sales_data.append((customer_id, product_id, quantity, total_amount, region, city, sale_date, sales_rep))
        
    cursor.executemany('''
    INSERT INTO sales (customer_id, product_id, quantity, total_amount, region, city, sale_date, sales_rep) 
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', sales_data)
    
    conn.commit()
    conn.close()
    print(f"Database seeded successfully with {len(sales_data)} sales records.")

if __name__ == '__main__':
    seed_database()
