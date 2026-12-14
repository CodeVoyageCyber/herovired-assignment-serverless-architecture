# Serverless Architecture Assignment — AWS Lambda and Boto3

This repository contains Lambda-ready Python implementations for all four tasks in the assignment brief. The handlers are designed to be pasted into Lambda as `lambda_function.py` with handler setting `lambda_function.lambda_handler`.

The task definitions below follow the assignment brief. Each assignment has two parts: **Steps followed to solve** describes the code and documentation prepared for this submission; **AWS setup and run steps** tells a user how to carry out and verify the task in AWS. AWS setup, deployment, and invocation were not performed for this submission.

## Evidence and scope

No AWS resources were created, changed, or invoked while preparing the Lambda implementations in this repository. The images under `screenshots/` are **illustrative workflow diagrams**, not AWS Console screenshots. The linked practical walkthrough contains screenshots from the supplied exercise record; they are not proof that the handlers in this repository were deployed. Capture fresh console and CloudWatch evidence for any new deployment.

## Practical walkthrough and console snapshots

See the [AWS Serverless Exercise walkthrough](aws-serverless-exercise.md) for the practical steps and console screenshots contained in the supplied DOCX. The Markdown version preserves all 31 embedded images in the adjacent `aws-serverless-exercise_media/` folder and includes the exercise code and notes. It covers EC2 start/stop, S3 cleanup, EBS snapshots, EC2 auto-tagging, and S3 encryption monitoring.

These are screenshots from the supplied exercise record and provide practical visual examples. They were not captured during the preparation of this repository's Lambda implementations; use the walkthrough as reference material and capture fresh invocation evidence for any new deployment.

## Repository contents

| Assignment | Lambda source | Function |
|---|---|---|
| 1. EC2 instance management | [`assignment1_ec2_instance_management/lambda_function.py`](assignment1_ec2_instance_management/lambda_function.py) | Stop running instances tagged `Action=Auto-Stop`; start stopped instances tagged `Action=Auto-Start`. |
| 2. S3 cleanup | [`assignment2_s3_cleanup/lambda_function.py`](assignment2_s3_cleanup/lambda_function.py) | Delete objects older than the configured retention period from one bucket. |
| 3. Encryption monitor | [`assignment3_unencrypted_s3_monitor/lambda_function.py`](assignment3_unencrypted_s3_monitor/lambda_function.py) | Report buckets that have no bucket-level server-side encryption configuration. |
| 4. EBS snapshots | [`assignment4_ebs_snapshot_cleanup/lambda_function.py`](assignment4_ebs_snapshot_cleanup/lambda_function.py) | Create a volume snapshot and remove expired snapshots created by this function for that volume. |

## Common Lambda setup

1. Choose one AWS Region and use it consistently for EC2 resources and the Lambda functions in assignments 1 and 4.
2. In **IAM → Roles**, create a role trusted by **Lambda** (`lambda.amazonaws.com`). Attach the task permissions described in each assignment below, plus the AWS managed `AWSLambdaBasicExecutionRole` policy for CloudWatch Logs.
3. In **Lambda → Create function**, choose **Author from scratch**, select a current Python 3 runtime, and select the role. Open `lambda_function.py`, paste the corresponding source file, and set the handler to `lambda_function.lambda_handler`.
4. Use **Test** with an empty JSON event `{}`. Review the execution result and the function's **Monitor → View CloudWatch logs** output. Keep the test event separate from any real production event.
5. Record screenshots of the resource/tag or bucket configuration, Lambda code/configuration, successful test result, and relevant CloudWatch log entries. Do not include access keys, account secrets, or other sensitive values in screenshots.

The assignment handout suggests broad managed policies for convenience. For a real account, use narrowly scoped permissions. The policy summaries below identify the actions the functions need; add resource ARNs for the resources you configure and the CloudWatch Logs permissions above.

## Assignment 1 — Manage EC2 instances by tag

### Task definition from `task.txt`

Automate starting and stopping EC2 instances based on tags: stop instances tagged `Action=Auto-Stop` and start instances tagged `Action=Auto-Start`. The task brief asks for two instances, a Lambda execution role with EC2 permissions, a Boto3 Lambda function, and a manual invocation to confirm the state changes.

### Steps followed to solve

1. Added `assignment1_ec2_instance_management/lambda_function.py` with an EC2 Boto3 client.
2. Queried instances using the `Action` tag and current state, so only running stop targets and stopped start targets are selected.
3. Called `stop_instances` and `start_instances` for non-empty ID lists, and logged and returned the affected IDs.
4. Documented the IAM actions, Lambda configuration, manual test, and evidence to capture.

### AWS setup and run steps

1. In **EC2 → Instances**, launch two test instances in the chosen Region. Add tag `Action=Auto-Stop` to one and `Action=Auto-Start` to the other.
2. Create a Lambda execution role with `ec2:DescribeInstances`, `ec2:StopInstances`, and `ec2:StartInstances`. `DescribeInstances` uses `Resource: "*"`; restrict start/stop to the intended instance ARNs when practical.
3. Deploy `assignment1_ec2_instance_management/lambda_function.py` and invoke it with `{}`.
4. Check the returned `stopped` and `started` ID lists, CloudWatch logs, and instance state in the EC2 console.

The handler only calls stop for currently running tagged instances and start for currently stopped tagged instances. Other states are skipped. Use disposable instances because invoking the function changes instance state.

![Illustrative Assignment 1 workflow; not an AWS Console screenshot](screenshots/assignment1-ec2-workflow.svg)

## Assignment 2 — Delete old S3 objects

### Task definition from `task.txt`

Automate deletion of files older than 30 days in a specific S3 bucket. The task brief asks for a bucket with test objects, an S3-authorized Lambda role, a Boto3 Lambda function, and a manual invocation to verify that only newer files remain.

### Steps followed to solve

1. Added `assignment2_s3_cleanup/lambda_function.py` with an S3 Boto3 client and `BUCKET_NAME` configuration.
2. Paginated `list_objects_v2` results and compared each object's `LastModified` value against a UTC cutoff (30 days by default; configurable for controlled testing).
3. Deleted expired keys in batches of up to 1,000, raised an error if S3 reported a failed deletion, and logged/returned the deleted keys.
4. Documented the IAM actions, test setup, manual invocation, and verification evidence.

### AWS setup and run steps

1. Create a test bucket in **S3** and upload test objects. S3 object `LastModified` is service-managed; changing your computer's clock does not make an uploaded object old. For a realistic test, use pre-existing test data or adjust the cutoff temporarily in a non-production test.
2. Create the Lambda role with `s3:ListBucket` on the bucket ARN and `s3:DeleteObject` on its object ARN, plus CloudWatch Logs permissions.
3. Deploy `assignment2_s3_cleanup/lambda_function.py`. Set Lambda environment variable `BUCKET_NAME` to the test bucket name. `RETENTION_DAYS` is optional and defaults to `30`.
4. Invoke `{}` and confirm the returned deleted key list, CloudWatch logs, and remaining objects in the bucket.

The function paginates object listings, compares timezone-aware S3 timestamps with the UTC cutoff, and deletes in batches of at most 1,000. Run it only against a bucket where deletion is intended.

![Illustrative Assignment 2 workflow; not an AWS Console screenshot](screenshots/assignment2-s3-cleanup-workflow.svg)

## Assignment 3 — Find buckets without encryption configuration

### Task definition from `task.txt`

Automate detection of S3 buckets without server-side encryption enabled. The task brief asks for several buckets with differing encryption configurations, a read-authorized Lambda role, a Boto3 Lambda function, and a manual invocation followed by review of the logs.

### Steps followed to solve

1. Added `assignment3_unencrypted_s3_monitor/lambda_function.py` with an S3 Boto3 client.
2. Listed buckets and checked each bucket's server-side encryption configuration.
3. Reported only the specific API response that means no encryption configuration exists; other errors are raised so access failures are not mislabeled as unencrypted buckets.
4. Logged and returned the bucket names, and documented permissions, deployment, invocation, and verification.

### AWS setup and run steps

1. Use existing buckets or create test buckets with different default encryption settings.
2. Create the Lambda role with `s3:ListAllMyBuckets` and `s3:GetEncryptionConfiguration` on the bucket resources, plus CloudWatch Logs permissions. Some IAM policy setups may require `s3:GetBucketLocation` for account-wide bucket inspection.
3. Deploy `assignment3_unencrypted_s3_monitor/lambda_function.py` and invoke `{}`.
4. Review the returned `unencrypted_buckets` list and CloudWatch logs. Compare the result with each bucket's **Properties → Default encryption** setting.

This checks whether a bucket-level default encryption configuration exists. An absent configuration is reported. Access denied and other service errors are raised instead of being incorrectly reported as unencrypted. S3 encrypts new objects by default in modern AWS behavior; this check specifically reports the bucket configuration targeted by the assignment.

![Illustrative Assignment 3 workflow; not an AWS Console screenshot](screenshots/assignment3-s3-encryption-workflow.svg)

## Assignment 4 — Create and clean up EBS snapshots

### Task definition from `task.txt`

Automate snapshots for specified EBS volumes and delete snapshots older than 30 days. The task brief asks for a volume ID, a Lambda role that can create and delete snapshots, a Boto3 Lambda function, and manual or scheduled invocation followed by verification.

### Steps followed to solve

1. Added `assignment4_ebs_snapshot_cleanup/lambda_function.py` with an EC2 Boto3 client and `VOLUME_ID` configuration.
2. Created a snapshot for that volume and tagged it with a marker identifying snapshots managed by this function.
3. Paginated snapshots for the configured volume and deleted only older-than-retention snapshots carrying the management tag, preserving unrelated snapshots.
4. Logged and returned the created/deleted IDs, and documented IAM actions, deployment, manual verification, and the optional EventBridge schedule.

### AWS setup and run steps

1. In **EC2 → Volumes**, choose an existing suitable test volume or create one, and note its ID. The Lambda and volume must be in the same Region. Consider snapshot cost and retention before using a real volume.
2. Create the Lambda role with `ec2:CreateSnapshot`, `ec2:DescribeSnapshots`, `ec2:DeleteSnapshot`, and `ec2:CreateTags`. Scope delete access to snapshots tagged `ManagedBy=ebs-snapshot-cleanup-lambda` where supported by your IAM policy, and restrict create to the intended volume where possible. Add CloudWatch Logs permissions.
3. Deploy `assignment4_ebs_snapshot_cleanup/lambda_function.py`. Set `VOLUME_ID` to the volume ID. `RETENTION_DAYS` is optional and defaults to `30`.
4. Invoke `{}` and check the returned created/deleted snapshot IDs, CloudWatch logs, and **EC2 → Snapshots**.
5. Optional: configure **Amazon EventBridge → Schedules** to invoke this Lambda periodically. Test manually before enabling a schedule.

Only snapshots for the configured volume that also carry this function's `ManagedBy` tag are eligible for deletion; unrelated snapshots are left alone. The newly created snapshot is excluded from cleanup during that invocation.

![Illustrative Assignment 4 workflow; not an AWS Console screenshot](screenshots/assignment4-ebs-snapshot-workflow.svg)

## Submission evidence checklist

For each task, add genuine screenshots showing (1) the resource setup and tags/configuration, (2) Lambda runtime, handler, role, and relevant environment variables, (3) the successful manual test result, and (4) the matching CloudWatch log output. Name them clearly, such as `assignment1-ec2-instance-tags.png` and `assignment1-lambda-test-and-logs.png`, and embed them in the relevant section above. The current SVGs explain the workflow but do not satisfy this evidence checklist.

## Implementation notes

- Boto3 is included in the managed Lambda Python runtime. No third-party package is required for these handlers.
- Configure Lambda timeout and memory to suit the number of resources being processed.
- The handlers return JSON-serializable dictionaries for convenient manual testing and emit affected resource IDs/names to the Lambda logs.
- Do not commit credentials, account IDs that you consider sensitive, or private infrastructure details.
