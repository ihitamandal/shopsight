import duckdb
import os
import boto3
from botocore import UNSIGNED
from botocore.config import Config

# Base URLs
BASE_URL = "https://kumo-public-datasets.s3.amazonaws.com/hm_with_images/"
ARTICLES_PATH = BASE_URL + "articles/part-00000-63ea08b0-f43e-48ff-83ad-d1b7212d7840-c000.snappy.parquet"
CUSTOMERS_PATH = BASE_URL + "customers/part-00000-9b749c0f-095a-448e-b555-cbfb0bb7a01c-c000.snappy.parquet"
TRANSACTIONS_URL = BASE_URL + "transactions/"

# S3 bucket info
BUCKET = "kumo-public-datasets"
TRANSACTIONS_PREFIX = "hm_with_images/transactions/"

# Local DuckDB database file
DB_PATH = "processed/shopsight.duckdb"
os.makedirs("processed", exist_ok=True)

# -----------------------------
# Step 1: List all parquet files under transactions folder
print("Listing all parquet files under transactions...")
s3 = boto3.client('s3', config=Config(signature_version=UNSIGNED))
paginator = s3.get_paginator('list_objects_v2')
pages = paginator.paginate(Bucket=BUCKET, Prefix=TRANSACTIONS_PREFIX)

transaction_files = []
for page in pages:
    for obj in page.get("Contents", []):
        key = obj["Key"]
        if key.endswith(".parquet"):
            url = f"https://{BUCKET}.s3.amazonaws.com/{key}"
            transaction_files.append(url)

print(f"Found {len(transaction_files)} transaction parquet files")

# Join all S3 URLs into a comma-separated string for DuckDB
transaction_files_str = ",".join(transaction_files)

# -----------------------------
# Step 2: Connect to DuckDB
con = duckdb.connect(DB_PATH)
print(f"Connected to DuckDB database at {DB_PATH}")

# Load httpfs extension for S3 access
con.execute("INSTALL httpfs;")
con.execute("LOAD httpfs;")
con.execute("SET s3_access_key_id='';")
con.execute("SET s3_secret_access_key='';")
con.execute("SET s3_session_token='';")
con.execute("SET s3_region='us-east-1';")  
con.execute("SET s3_url_style='path';")

# -----------------------------
# Step 3: Load articles and customers tables
print("Loading articles from S3...")
con.execute(f"""
CREATE OR REPLACE TABLE articles AS
SELECT * FROM '{ARTICLES_PATH}'
""")
print("✅ Articles table created")

print("Loading customers from S3...")
con.execute(f"""
CREATE OR REPLACE TABLE customers AS
SELECT * FROM '{CUSTOMERS_PATH}'
""")
print("✅ Customers table created")

# DuckDB can read multiple URLs as a list of strings
# Wrap each URL in single quotes
transaction_files_quoted = [f"'{f}'" for f in transaction_files]
files_str = ",".join(transaction_files_quoted)

# -----------------------------
# Step 4: Load transactions
if transaction_files:
    # wrap each URL in single quotes
    files_quoted = [f"'{f}'" for f in transaction_files]
    files_str = ",".join(files_quoted)

    con.execute(f"""
    CREATE OR REPLACE TABLE transactions AS
    SELECT * FROM read_parquet([{files_str}])
    """)
    print("✅ Transactions table created")
else:
    print("⚠️ No transaction files found!")

con.execute("""
CREATE OR REPLACE TABLE merged AS
SELECT
    t.*,
    a.* EXCLUDE(article_id),       -- avoid duplicate article_id
    c.* EXCLUDE(customer_id)       -- avoid duplicate customer_id
FROM transactions t
LEFT JOIN articles a
    ON t.article_id = a.article_id
LEFT JOIN customers c
    ON t.customer_id = c.customer_id
""")

print("✅ merged table created.")

# -----------------------------
# Step 5: Optional row counts
articles_count = con.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
customers_count = con.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
transactions_count = con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
merged_count = con.execute("SELECT COUNT(*) FROM merged").fetchone()[0]

print(f"Articles rows: {articles_count}")
print(f"Customers rows: {customers_count}")
print(f"Transactions rows: {transactions_count}")
print(f"Merged rows: {merged_count}")
