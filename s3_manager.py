"""
AWS S3 File Manager
Cloud Computing Project | Python + Boto3
Upload, download, list, and manage files in AWS S3 buckets.
"""

import os
import sys
from pathlib import Path

try:
    import boto3
    from botocore.exceptions import ClientError, NoCredentialsError
except ImportError:
    print("boto3 not installed. Run: pip install boto3")
    sys.exit(1)


class S3Manager:
    """Simple AWS S3 file manager using Boto3."""

    def __init__(self, region: str = "us-east-1"):
        try:
            self.s3 = boto3.client("s3", region_name=region)
            self.region = region
            print(f"  Connected to AWS S3 ({region})")
        except NoCredentialsError:
            print("  [ERROR] AWS credentials not found.")
            print("  Run 'aws configure' or set AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY")
            sys.exit(1)

    # ── Bucket Operations ──────────────────────────────────────────────

    def create_bucket(self, bucket_name: str) -> bool:
        """Create a new S3 bucket."""
        try:
            if self.region == "us-east-1":
                self.s3.create_bucket(Bucket=bucket_name)
            else:
                self.s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={"LocationConstraint": self.region}
                )
            print(f"  [OK] Bucket '{bucket_name}' created.")
            return True
        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return False

    def list_buckets(self) -> list:
        """List all S3 buckets in the account."""
        try:
            response = self.s3.list_buckets()
            buckets = response.get("Buckets", [])
            if not buckets:
                print("  No buckets found.")
            else:
                print(f"\n  {'BUCKET NAME':<40} {'CREATED'}")
                print(f"  {'─'*60}")
                for b in buckets:
                    print(f"  {b['Name']:<40} {b['CreationDate'].strftime('%Y-%m-%d')}")
            return buckets
        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return []

    def delete_bucket(self, bucket_name: str, force: bool = False) -> bool:
        """Delete a bucket (must be empty unless force=True)."""
        try:
            if force:
                # Delete all objects first
                objects = self.list_files(bucket_name, print_results=False)
                if objects:
                    self.s3.delete_objects(
                        Bucket=bucket_name,
                        Delete={"Objects": [{"Key": o["Key"]} for o in objects]}
                    )
            self.s3.delete_bucket(Bucket=bucket_name)
            print(f"  [OK] Bucket '{bucket_name}' deleted.")
            return True
        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return False

    # ── File Operations ────────────────────────────────────────────────

    def upload_file(self, local_path: str, bucket_name: str, s3_key: str = None) -> bool:
        """Upload a local file to S3."""
        path = Path(local_path)
        if not path.exists():
            print(f"  [ERROR] File not found: {local_path}")
            return False

        s3_key = s3_key or path.name
        file_size = path.stat().st_size

        try:
            print(f"  Uploading '{path.name}' ({file_size:,} bytes) → s3://{bucket_name}/{s3_key}")
            self.s3.upload_file(str(path), bucket_name, s3_key)
            print(f"  [OK] Upload complete.")
            return True
        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return False

    def download_file(self, bucket_name: str, s3_key: str, local_path: str = None) -> bool:
        """Download a file from S3 to local disk."""
        local_path = local_path or os.path.basename(s3_key)
        try:
            print(f"  Downloading s3://{bucket_name}/{s3_key} → '{local_path}'")
            self.s3.download_file(bucket_name, s3_key, local_path)
            print(f"  [OK] Download complete.")
            return True
        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return False

    def list_files(self, bucket_name: str, prefix: str = "", print_results: bool = True) -> list:
        """List files in an S3 bucket, optionally filtered by prefix."""
        try:
            paginator = self.s3.get_paginator("list_objects_v2")
            pages = paginator.paginate(Bucket=bucket_name, Prefix=prefix)

            objects = []
            for page in pages:
                objects.extend(page.get("Contents", []))

            if print_results:
                if not objects:
                    print("  Bucket is empty.")
                else:
                    print(f"\n  {'KEY':<45} {'SIZE':>10}  {'LAST MODIFIED'}")
                    print(f"  {'─'*75}")
                    for obj in objects:
                        size_kb = obj["Size"] / 1024
                        modified = obj["LastModified"].strftime("%Y-%m-%d %H:%M")
                        print(f"  {obj['Key']:<45} {size_kb:>8.1f} KB  {modified}")
                    print(f"\n  {len(objects)} object(s) found.")
            return objects

        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return []

    def delete_file(self, bucket_name: str, s3_key: str) -> bool:
        """Delete a file from S3."""
        try:
            self.s3.delete_object(Bucket=bucket_name, Key=s3_key)
            print(f"  [OK] Deleted s3://{bucket_name}/{s3_key}")
            return True
        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return False

    def generate_presigned_url(self, bucket_name: str, s3_key: str, expiry: int = 3600) -> str:
        """Generate a temporary public URL for a private S3 file."""
        try:
            url = self.s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": bucket_name, "Key": s3_key},
                ExpiresIn=expiry
            )
            print(f"  Pre-signed URL (valid {expiry//60} minutes):")
            print(f"  {url}")
            return url
        except ClientError as e:
            print(f"  [ERROR] {e.response['Error']['Message']}")
            return ""


def main():
    print("\n=== AWS S3 File Manager ===")
    print("   Cloud Computing Tool | Python + Boto3\n")

    region = input("AWS region (default: us-east-1): ").strip() or "us-east-1"
    manager = S3Manager(region)

    while True:
        print("\n" + "─"*40)
        print("  1.  List all buckets")
        print("  2.  Create a bucket")
        print("  3.  List files in bucket")
        print("  4.  Upload file")
        print("  5.  Download file")
        print("  6.  Delete file")
        print("  7.  Generate pre-signed URL")
        print("  8.  Delete bucket")
        print("  9.  Exit")
        choice = input("\nChoice: ").strip()

        if choice == "1":
            manager.list_buckets()

        elif choice == "2":
            name = input("  New bucket name: ").strip()
            manager.create_bucket(name)

        elif choice == "3":
            bucket = input("  Bucket name: ").strip()
            prefix = input("  Filter prefix (Enter to list all): ").strip()
            manager.list_files(bucket, prefix)

        elif choice == "4":
            local = input("  Local file path: ").strip()
            bucket = input("  Target bucket: ").strip()
            key = input("  S3 key/name (Enter = same filename): ").strip() or None
            manager.upload_file(local, bucket, key)

        elif choice == "5":
            bucket = input("  Bucket name: ").strip()
            key = input("  S3 file key: ").strip()
            dest = input("  Save as (Enter = same name): ").strip() or None
            manager.download_file(bucket, key, dest)

        elif choice == "6":
            bucket = input("  Bucket name: ").strip()
            key = input("  S3 file key: ").strip()
            manager.delete_file(bucket, key)

        elif choice == "7":
            bucket = input("  Bucket name: ").strip()
            key = input("  S3 file key: ").strip()
            expiry = int(input("  Expiry in seconds (default 3600): ") or 3600)
            manager.generate_presigned_url(bucket, key, expiry)

        elif choice == "8":
            bucket = input("  Bucket name: ").strip()
            force = input("  Force delete all files first? (y/n): ").lower() == "y"
            manager.delete_bucket(bucket, force)

        elif choice == "9":
            print("Goodbye!\n")
            break
