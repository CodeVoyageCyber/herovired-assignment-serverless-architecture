# Assignment delivery tracker

The repository contains source code and setup documentation for all four tasks. No AWS resources were created or modified, and no Lambda was deployed or invoked. The workflow diagrams in `screenshots/` are explicitly illustrative, not AWS console evidence.

## Deliverables

- [x] Assignment 1: EC2 start/stop by `Action` tag.
- [x] Assignment 2: S3 object cleanup using UTC age cutoff and paginated listing.
- [x] Assignment 3: report buckets with no bucket-level server-side encryption configuration.
- [x] Assignment 4: create volume snapshots and clean up only this handler's tagged snapshots past retention.
- [x] README with deployment steps, permission guidance, test instructions, and screenshot checklist.
- [x] Clearly labeled workflow illustrations in `screenshots/`.
- [ ] Perform AWS setup, deployment, and invocation; add authentic AWS console and CloudWatch screenshots if required for grading.

## Open configuration values

- Choose an AWS Region for EC2 and EBS resources.
- Assignment 2 Lambda environment: `BUCKET_NAME` (required), `RETENTION_DAYS` (optional; default `30`).
- Assignment 4 Lambda environment: `VOLUME_ID` (required), `RETENTION_DAYS` (optional; default `30`).

## Submission layout

```text
README.md
PLAN.md
task.txt
assignment1_ec2_instance_management/lambda_function.py
assignment2_s3_cleanup/lambda_function.py
assignment3_unencrypted_s3_monitor/lambda_function.py
assignment4_ebs_snapshot_cleanup/lambda_function.py
screenshots/                         # labeled workflow illustrations; not AWS evidence
```
