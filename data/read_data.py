import boto3
from botocore import UNSIGNED
from botocore.config import Config
import pandas as pd

def save_data():
    # Read articles parquet
    articles_url = "https://kumo-public-datasets.s3.amazonaws.com/hm_with_images/articles/part-00000-63ea08b0-f43e-48ff-83ad-d1b7212d7840-c000.snappy.parquet"
    articles_df = pd.read_parquet(articles_url, engine="pyarrow")

    customers_url = "https://kumo-public-datasets.s3.amazonaws.com/hm_with_images/customers/part-00000-9b749c0f-095a-448e-b555-cbfb0bb7a01c-c000.snappy.parquet"
    customers_df = pd.read_parquet(customers_url, engine="pyarrow")

    print("Articles shape:", articles_df.shape)
    print("Customers shape:", customers_df.shape)
    print(articles_df.head())
    print(customers_df.head())

def list_data():
    s3 = boto3.client("s3", config=Config(signature_version=UNSIGNED))
    bucket = "kumo-public-datasets"
    prefix = "hm_with_images/transactions/"  # folder to inspect

    # Use paginator to handle large numbers of files
    paginator = s3.get_paginator("list_objects_v2")
    pages = paginator.paginate(Bucket=bucket, Prefix=prefix)

    files = []
    for page in pages:
        for obj in page.get("Contents", []):
            key = obj["Key"]
            files.append(key)

    # Print all files or just a sample
    print(f"Found {len(files)} files under {prefix}:\n")
    for f in files:
        print(f)

if __name__ == "__main__":
    list_data()