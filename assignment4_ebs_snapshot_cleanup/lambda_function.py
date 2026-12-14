"""Create a tagged EBS snapshot and remove this function's old snapshots."""

import logging
import os
from datetime import datetime, timedelta, timezone

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)
ec2 = boto3.client("ec2")
MANAGED_TAG = {"Key": "ManagedBy", "Value": "ebs-snapshot-cleanup-lambda"}


def lambda_handler(event, context):
    volume_id = os.environ["VOLUME_ID"]
    retention_days = int(os.environ.get("RETENTION_DAYS", "30"))
    now = datetime.now(timezone.utc)
    snapshot = ec2.create_snapshot(
        VolumeId=volume_id,
        Description=f"Automated backup for {volume_id}",
        TagSpecifications=[
            {
                "ResourceType": "snapshot",
                "Tags": [MANAGED_TAG, {"Key": "SourceVolume", "Value": volume_id}],
            }
        ],
    )
    created_id = snapshot["SnapshotId"]
    cutoff = now - timedelta(days=retention_days)
    paginator = ec2.get_paginator("describe_snapshots")
    deleted = []
    for page in paginator.paginate(
        OwnerIds=["self"],
        Filters=[
            {"Name": "volume-id", "Values": [volume_id]},
            {"Name": "tag:ManagedBy", "Values": [MANAGED_TAG["Value"]]},
        ],
    ):
        for item in page.get("Snapshots", []):
            if item["SnapshotId"] != created_id and item["StartTime"] < cutoff:
                ec2.delete_snapshot(SnapshotId=item["SnapshotId"])
                deleted.append(item["SnapshotId"])
    logger.info("Created snapshot: %s", created_id)
    logger.info("Deleted expired snapshots: %s", deleted)
    return {"created_snapshot": created_id, "deleted_snapshots": deleted}
