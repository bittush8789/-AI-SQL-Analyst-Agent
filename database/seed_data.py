import sqlite3
import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
import os

fake = Faker(['en_IN'])

# Constants
DB_PATH = os.path.join(os.path.dirname(__file__), 'company.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

INDIAN_CITIES = [
    ('Delhi', 'North'), ('Mumbai', 'West'), ('Bengaluru', 'South'), 
    ('Hyderabad', 'South'), ('Pune', 'West'), ('Chennai', 'South'), 
    ('Kolkata', 'East'), ('Jaipur', 'North'), ('Noida', 'North'), ('Gurugram', 'North')
]

INDUSTRIES = ['Retail', 'SaaS', 'Finance', 'Healthcare', 'Logistics']
CATEGORIES = ['Electronics', 'Fashion', 'Grocery', 'Software', 'Subscription']
PAYMENT_STATUSES = ['Paid', 'Paid', 'Paid', 'Paid', 'Unpaid', 'Pending']
REFUND_REASONS = ['Defective', 'Changed Mind', 'Late Delivery', 'Wrong Item', 'Size Issue']

def init_db():
    conn = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH, 'r') as f:
        conn.executescript(f.read())
    conn.close()
    print(f"Database initialized at {DB_PATH}")

def seed_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Seeding customers...")
    customers = []
    for _ in range(5000):
        city, region = random.choice(INDIAN_CITIES)
        customers.append((
            fake.name(),
            fake.unique.email(),
            city,
            fake.state(),
            'India',
            random.choice(INDUSTRIES),
            fake.date_between(start_date='-3y', end_date='today')
        ))
    cursor.executemany('INSERT INTO customers (name, email, city, state, country, industry, signup_date) VALUES (?, ?, ?, ?, ?, ?, ?)', customers)

    print("Seeding products...")
    products = []
    product_names = {
        'Electronics': ['Smartphone', 'Laptop', 'Smartwatch', 'Headphones', 'Tablet'],
        'Fashion': ['T-Shirt', 'Jeans', 'Sneakers', 'Jacket', 'Saree'],
        'Grocery': ['Basmati Rice', 'Olive Oil', 'Spices', 'Organic Honey', 'Tea'],
        'Software': ['Antivirus', 'CRM License', 'Video Editor', 'Accounting Tool', 'Cloud Storage'],
        'Subscription': ['Premium Plan', 'Basic Plan', 'Enterprise Plan', 'Monthly Sub', 'Yearly Sub']
    }
    
    for category in CATEGORIES:
        for name in product_names[category]:
            price = round(random.uniform(500, 50000), 2)
            cost = round(price * random.uniform(0.5, 0.8), 2)
            products.append((name, category, price, cost, fake.date_between(start_date='-4y', end_date='-1y')))
    cursor.executemany('INSERT INTO products (name, category, price, cost, launch_date) VALUES (?, ?, ?, ?, ?)', products)

    print("Seeding employees...")
    employees = []
    for _ in range(500):
        city, region = random.choice(INDIAN_CITIES)
        employees.append((
            fake.name(),
            random.choice(['Sales', 'Marketing', 'Support', 'IT', 'HR']),
            region,
            random.randint(30000, 150000),
            fake.date_between(start_date='-5y', end_date='today'),
            fake.name()
        ))
    cursor.executemany('INSERT INTO employees (name, department, region, salary, join_date, manager) VALUES (?, ?, ?, ?, ?, ?)', employees)

    print("Seeding orders (this might take a moment)...")
    # Fetch IDs
    cursor.execute("SELECT id FROM customers")
    customer_ids = [r[0] for r in cursor.fetchall()]
    cursor.execute("SELECT id, price, category FROM products")
    products_info = cursor.fetchall()
    cursor.execute("SELECT name, region FROM employees WHERE department='Sales'")
    sales_reps = cursor.fetchall()

    orders = []
    start_date = datetime.now() - timedelta(days=365*2)
    
    for i in range(50000):
        cust_id = random.choice(customer_ids)
        prod_id, price, category = random.choice(products_info)
        city, region = random.choice(INDIAN_CITIES)
        
        # Realistic Sales Logic
        order_date = start_date + timedelta(days=random.randint(0, 730))
        
        # Diwali Spike (Oct-Nov)
        if order_date.month in [10, 11]:
            quantity = random.randint(2, 5)
        else:
            quantity = random.randint(1, 3)

        # Region Trends
        if region == 'North' and order_date.month in [11, 12, 1]:
            # Winter spike in North
            price *= 1.2
        
        if region == 'South' and category == 'Electronics':
            # South prefers electronics
            quantity += 1

        # Fashion peaks in festive season
        if category == 'Fashion' and order_date.month in [9, 10]:
            quantity += 2

        amount = price * quantity
        discount = amount * random.choice([0, 0, 0, 0.05, 0.1, 0.15])
        final_amount = amount - discount
        
        rep_name, rep_region = random.choice(sales_reps)
        
        orders.append((
            cust_id, prod_id, region, city, quantity, 
            round(final_amount, 2), round(discount, 2), 
            order_date.strftime('%Y-%m-%d'), 
            random.choice(PAYMENT_STATUSES),
            rep_name
        ))
        
        if i % 10000 == 0:
            print(f"Generated {i} orders...")

    cursor.executemany('''
        INSERT INTO orders (customer_id, product_id, region, city, quantity, amount, discount, order_date, payment_status, sales_rep) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', orders)

    print("Seeding refunds...")
    cursor.execute("SELECT id, amount, order_date FROM orders WHERE payment_status='Paid'")
    paid_orders = cursor.fetchall()
    
    refunds = []
    # Refund spike after sales (festive season)
    for order in random.sample(paid_orders, 5000):
        order_id, amount, o_date = order
        order_dt = datetime.strptime(o_date, '%Y-%m-%d')
        
        refund_date = order_dt + timedelta(days=random.randint(1, 15))
        
        # Higher refund rate after Diwali
        refund_chance = 0.1 if order_dt.month in [10, 11] else 0.05
        
        refunds.append((
            order_id,
            round(amount * random.uniform(0.8, 1.0), 2),
            random.choice(REFUND_REASONS),
            refund_date.strftime('%Y-%m-%d')
        ))

    cursor.executemany('INSERT INTO refunds (order_id, refund_amount, reason, refund_date) VALUES (?, ?, ?, ?)', refunds)

    conn.commit()
    conn.close()
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    init_db()
    seed_data()
