import boto3
from botocore import UNSIGNED
from botocore.config import Config
import pandas as pd
from io import StringIO
import os

def download_public_s3_folder(bucket_name, prefix, local_dir):
    """
    Download all files from a public S3 bucket folder (no credentials required).
    """
    # Create unsigned S3 client
    s3 = boto3.client("s3", config=Config(signature_version=UNSIGNED))

    os.makedirs(local_dir, exist_ok=True)

    # List all objects under prefix
    paginator = s3.get_paginator("list_objects_v2")
    pages = paginator.paginate(Bucket=bucket_name, Prefix=prefix)

    total_files = 0
    for page in pages:
        for obj in page.get("Contents", []):
            key = obj["Key"]
            if key.endswith("/"):  # skip directories
                continue
            local_path = os.path.join(local_dir, os.path.relpath(key, prefix))
            os.makedirs(os.path.dirname(local_path), exist_ok=True)

            # Download with progress bar
            total_files += 1
            with open(local_path, "wb") as f:
                s3.download_fileobj(bucket_name, key, f)

    print(f"✅ Download complete: {total_files} files saved to '{local_dir}'")

if __name__ == "__main__":
    BUCKET = "kumo-public-datasets"
    PREFIX = "hm_with_images/"
    LOCAL_DIR = "./hm_with_images"

    print(f"Downloading files from s3://{BUCKET}/{PREFIX} ...")
    download_public_s3_folder(BUCKET, PREFIX, LOCAL_DIR)