import csv
import io
import os
import random
from datetime import datetime, timedelta
import boto3
from dotenv import load_dotenv

# Load AWS credentials from .env
load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
S3_BUCKET = os.getenv("S3_BUCKET")

PRODUCTS = [
    ("P101", "Wireless Mouse", 799.00),
    ("P102", "Mechanical Keyboard", 2499.00),
    ("P103", "USB-C Hub", 1299.00),
    ("P104", "27-inch Monitor", 15999.00),
    ("P105", "Laptop Stand", 999.00),
]
STATUSES = ["COMPLETED", "PENDING", "SHIPPED", "CANCELLED"]


def generate_orders_csv(num_rows: int = 100) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "order_id",
        "customer_id",
        "product_id",
        "product_name",
        "quantity",
        "unit_price",
        "order_status",
        "order_timestamp",
    ])

    generated_rows = []
    base_date = datetime.now()

    for i in range(1, num_rows + 1):
        # ~5% duplicate order_id for ETL deduplication testing
        if i > 10 and random.random() < 0.05:
            dup_row = random.choice(generated_rows).copy()
            generated_rows.append(dup_row)
            writer.writerow(dup_row)
            continue

        order_id = f"ORD-{base_date.strftime('%Y%m%d')}-{1000 + i}"
        customer_id = f"CUST-{random.randint(100, 500)}"
        prod_id, prod_name, price = random.choice(PRODUCTS)

        # ~5% null quantity for ETL data-cleaning testing
        quantity = "" if random.random() < 0.05 else random.randint(1, 5)
        status = random.choice(STATUSES)
        order_ts = (
            base_date - timedelta(minutes=random.randint(0, 1440))
        ).strftime("%Y-%m-%d %H:%M:%S")

        row = [
            order_id,
            customer_id,
            prod_id,
            prod_name,
            quantity,
            price,
            status,
            order_ts,
        ]
        generated_rows.append(row)
        writer.writerow(row)

    return output.getvalue()


def upload_to_s3(csv_content: str, file_key: str):
    s3_client = boto3.client(
        "s3",
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        region_name=AWS_REGION,
    )
    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=file_key,
        Body=csv_content.encode("utf-8"),
        ContentType="text/csv",
    )
    print(f"Successfully uploaded to s3://{S3_BUCKET}/{file_key}")


if __name__ == "__main__":
    today_str = datetime.now().strftime("%Y-%m-%d")
    s3_key = f"raw/orders/orders_{today_str}.csv"
    csv_data = generate_orders_csv(num_rows=100)
    upload_to_s3(csv_data, s3_key)