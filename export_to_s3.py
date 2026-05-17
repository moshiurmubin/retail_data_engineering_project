import pandas as pd
from sqlalchemy import create_engine
import boto3
from io import StringIO
from datetime import datetime

# ---------------- MYSQL CONNECTION ----------------
MYSQL_USER = "root"
MYSQL_PASSWORD = "1234"
MYSQL_HOST = "localhost"
MYSQL_DATABASE = "retail_warehouse_db"

engine = create_engine(
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}/{MYSQL_DATABASE}"
)

# ---------------- AWS CONFIG ----------------
AWS_ACCESS_KEY = "AKIATBAYTPHD6LW3ZC46"
AWS_SECRET_KEY = "N/0MCjdeAMljaidIMmVIjjdk3dftcK5k4b+tTE0"
BUCKET_NAME = "mubin-retail-project"

s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

# ---------------- TABLES ----------------
tables = [
    "customers",
    "products",
    "orders",
    "feedback",
    "delivery",
    "warehouse_processing"
]

# ---------------- EXPORT PROCESS ----------------
for table in tables:

    print(f"Processing table: {table}")

    query = f"SELECT * FROM {table}"

    df = pd.read_sql(query, engine)

    csv_buffer = StringIO()

    df.to_csv(csv_buffer, index=False)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    s3_path = f"raw/{table}/{table}_{timestamp}.csv"

    s3_client.put_object(
        Bucket=BUCKET_NAME,
        Key=s3_path,
        Body=csv_buffer.getvalue()
    )

    print(f"Uploaded to S3: {s3_path}")

print("All tables uploaded successfully!")