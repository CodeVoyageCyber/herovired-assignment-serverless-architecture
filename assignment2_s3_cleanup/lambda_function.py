"""Delete objects older than a configurable number of days from one S3 bucket."""

import logging
import os
from datetime import datetime, timedelta, timezone

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)
s3 = boto3.client("s3")


def lambda_handler(event, context):
    bucket = os.environ["BUCKET_NAME"]
    retention_days = int(os.environ.get("RETENTION_DAYS", "30"))
    cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
    paginator = s3.get_paginator("list_objects_v2")
    deleted = []
    batch = []

    for page in paginator.paginate(Bucket=bucket):
        for obj in page.get("Contents", []):
            if obj["LastModified"] < cutoff:
                batch.append({"Key": obj["Key"]})
                if len(batch) == 1000:
                    _delete_batch(bucket, batch, deleted)
                    batch = []
    if batch:
        _delete_batch(bucket, batch, deleted)

    logger.info("Deleted %d expired objects from %s: %s", len(deleted), bucket, deleted)
    return {"bucket": bucket, "deleted": deleted, "retention_days": retention_days}


def _delete_batch(bucket, objects, deleted):
    response = s3.delete_objects(Bucket=bucket, Delete={"Objects": objects, "Quiet": True})
    errors = response.get("Errors", [])
    if errors:
        logger.error("S3 returned deletion errors: %s", errors)
        raise RuntimeError(f"Failed to delete {len(errors)} object(s) from {bucket}")
    deleted.extend(item["Key"] for item in objects)
