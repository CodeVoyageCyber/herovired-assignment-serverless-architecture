"""Start and stop EC2 instances based on their Action tag."""

import logging

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)
ec2 = boto3.client("ec2")


def _instance_ids(action: str) -> list[str]:
    state = "running" if action == "Auto-Stop" else "stopped"
    response = ec2.describe_instances(
        Filters=[
            {"Name": "tag:Action", "Values": [action]},
            {"Name": "instance-state-name", "Values": [state]},
        ]
    )
    return [
        instance["InstanceId"]
        for reservation in response.get("Reservations", [])
        for instance in reservation.get("Instances", [])
    ]


def lambda_handler(event, context):
    """Stop running Auto-Stop instances and start stopped Auto-Start instances."""
    stopped = _instance_ids("Auto-Stop")
    started = _instance_ids("Auto-Start")
    if stopped:
        ec2.stop_instances(InstanceIds=stopped)
    if started:
        ec2.start_instances(InstanceIds=started)
    logger.info("Stopped instances: %s", stopped)
    logger.info("Started instances: %s", started)
    return {"stopped": stopped, "started": started}
