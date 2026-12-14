# Graded Assignment: Serverless Architecture (AWS Lambda + Boto3)

Working plan and submission tracker. This file is updated as each task is completed and is committed to GitHub along with the code and documentation.

## Requirement Summary

- Submit Python code in GitHub and share the repo link.
- Provide brief documentation of the steps followed, with screenshots.
- Graded on: correctness of code, task completion, clarity/organization of docs.
- **Only 4 tasks are required for grading.** This assignment has exactly 4 tasks, so we will attempt **all 4**.

## Deliverables per Task

Each task produces:
1. A Lambda-ready Python file (`lambda_function.py` with a `lambda_handler`).
2. A section in the documentation describing setup steps.
3. Screenshots of the AWS Console steps and the invocation result/logs.

---

## Tasks

### Assignment 1 — Automated EC2 Instance Management by Tag
**Goal:** Lambda that stops instances tagged `Action=Auto-Stop` and starts instances tagged `Action=Auto-Start`.

- [ ] Create two `t2.micro` EC2 instances.
- [ ] Tag instance A: key `Action`, value `Auto-Stop`.
- [ ] Tag instance B: key `Action`, value `Auto-Start`.
- [ ] Create IAM role for Lambda with `AmazonEC2FullAccess`.
- [ ] Create Lambda function (Python 3.x), assign the role.
- [ ] Code: boto3 EC2 client → describe by tag → stop Auto-Stop, start Auto-Start → log affected instance IDs.
- [ ] Manually invoke, confirm state changes in EC2 dashboard.
- [ ] Screenshots + docs.

**Code:** `assignment1_ec2_instance_management/lambda_function.py`

### Assignment 2 — S3 Bucket Cleanup (files older than 30 days)
**Goal:** Lambda that deletes objects older than 30 days from a target bucket.

- [ ] Create an S3 bucket, upload files (some older than 30 days).
- [ ] Create IAM role for Lambda with `AmazonS3FullAccess`.
- [ ] Create Lambda function (Python 3.x), assign the role.
- [ ] Code: boto3 S3 client → list objects → delete those older than 30 days → log deleted names.
- [ ] Manually invoke, confirm only newer files remain.
- [ ] Screenshots + docs.

**Code:** `assignment2_s3_cleanup/lambda_function.py`

### Assignment 3 — Monitor Unencrypted S3 Buckets
**Goal:** Lambda that detects S3 buckets without server-side encryption.

- [ ] Create a few buckets; leave a couple without server-side encryption.
- [ ] Create IAM role for Lambda with `AmazonS3ReadOnlyAccess`.
- [ ] Create Lambda function (Python 3.x), assign the role.
- [ ] Code: boto3 S3 client → list buckets → check `get_bucket_encryption` → log unencrypted bucket names.
- [ ] Manually invoke, review logs.
- [ ] Screenshots + docs.

**Code:** `assignment3_unencrypted_s3_monitor/lambda_function.py`

### Assignment 4 — EBS Snapshot + Cleanup
**Goal:** Lambda that snapshots a specified EBS volume and deletes snapshots older than 30 days.

- [ ] Identify/create an EBS volume; note the volume ID.
- [ ] Create IAM role for Lambda with `AmazonEC2FullAccess`.
- [ ] Create Lambda function (Python 3.x), assign the role.
- [ ] Code: boto3 EC2 client → create snapshot → list snapshots → delete those older than 30 days → log created/deleted IDs.
- [ ] (Bonus) Attach CloudWatch Events/EventBridge schedule (e.g., weekly).
- [ ] Manually invoke or wait for schedule; confirm snapshot created and old ones deleted.
- [ ] Screenshots + docs.

**Code:** `assignment4_ebs_snapshot_cleanup/lambda_function.py`

---

## Proposed Repository Layout

```
Graded Assignment On Serverless Architecture/
├── task.txt
├── PLAN.md                         <- this file
├── README.md                       <- submission documentation (steps + screenshots)
├── assignment1_ec2_instance_management/
│   └── lambda_function.py
├── assignment2_s3_cleanup/
│   └── lambda_function.py
├── assignment3_unencrypted_s3_monitor/
│   └── lambda_function.py
├── assignment4_ebs_snapshot_cleanup/
│   └── lambda_function.py
└── screenshots/                    <- console + log screenshots per assignment
```

## Execution Order

1. Write all four `lambda_function.py` files (local, reviewable).
2. Set up AWS resources per task in the console.
3. Deploy each Lambda, assign IAM role, invoke, capture screenshots.
4. Fill `README.md` with steps + screenshots.
5. Commit and push to GitHub; share the link.

## Open Items / Decisions

- Region to use for all resources: _TBD_.
- Whether to deploy via console copy-paste or zip upload: default to console paste (simplest for grading).
- Snapshot/age logic uses timezone-aware UTC (`datetime.now(timezone.utc)`) to compare against AWS timestamps.

## Progress Log

- 2026-12-14: Read `task.txt`, created `PLAN.md`.
