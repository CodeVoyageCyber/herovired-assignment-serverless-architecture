"""Report S3 buckets that have no server-side encryption configuration."""

import logging

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)
s3 = boto3.client("s3")


def lambda_handler(event, context):
    response = s3.list_buckets()
    unencrypted = []
    for bucket in response.get("Buckets", []):
        name = bucket["Name"]
        try:
            s3.get_bucket_encryption(Bucket=name)
        except ClientError as error:
            code = error.response.get("Error", {}).get("Code", "")
            if code in {"ServerSideEncryptionConfigurationNotFoundError", "NoSuchEncryptionConfiguration"}:
                unencrypted.append(name)
            else:
                # Permission and service errors must not be mistaken for missing encryption.
                logger.exception("Could not inspect encryption for bucket %s", name)
                raise
    logger.info("Buckets without an encryption configuration: %s", unencrypted)
    return {"unencrypted_buckets": unencrypted}
