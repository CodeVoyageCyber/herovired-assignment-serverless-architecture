# Serverless Architecture Assignment — AWS Lambda and Boto3

This repository contains Lambda-ready Python implementations for all four tasks in the assignment brief. The handlers are designed to be pasted into Lambda as `lambda_function.py` with handler setting `lambda_function.lambda_handler`.

## Evidence and scope

The code and walkthrough documentation are prepared without creating, changing, or invoking AWS resources. The images under `screenshots/` are **illustrative workflow diagrams**, not screenshots from the AWS Console or proof of deployment. No AWS account activity or invocation logs are represented here. To meet the assignment's screenshot evidence requirement, capture your own console and CloudWatch screenshots while following the steps below, and replace or supplement the illustrations with those authentic screenshots.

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

### Setup and run

1. In **EC2 → Instances**, launch two test instances in the chosen Region. Add tag `Action=Auto-Stop` to one and `Action=Auto-Start` to the other.
2. Create a Lambda execution role with `ec2:DescribeInstances`, `ec2:StopInstances`, and `ec2:StartInstances`. `DescribeInstances` uses `Resource: "*"`; restrict start/stop to the intended instance ARNs when practical.
3. Deploy `assignment1_ec2_instance_management/lambda_function.py` and invoke it with `{}`.
4. Check the returned `stopped` and `started` ID lists, CloudWatch logs, and instance state in the EC2 console.

The handler only calls stop for currently running tagged instances and start for currently stopped tagged instances. Other states are skipped. Use disposable instances because invoking the function changes instance state.

![Illustrative Assignment 1 workflow; not an AWS Console screenshot](screenshots/assignment1-ec2-workflow.svg)

## Assignment 2 — Delete old S3 objects

### Setup and run

1. Create a test bucket in **S3** and upload test objects. S3 object `LastModified` is service-managed; changing your computer's clock does not make an uploaded object old. For a realistic test, use pre-existing test data or adjust the cutoff temporarily in a non-production test.
2. Create the Lambda role with `s3:ListBucket` on the bucket ARN and `s3:DeleteObject` on its object ARN, plus CloudWatch Logs permissions.
3. Deploy `assignment2_s3_cleanup/lambda_function.py`. Set Lambda environment variable `BUCKET_NAME` to the test bucket name. `RETENTION_DAYS` is optional and defaults to `30`.
4. Invoke `{}` and confirm the returned deleted key list, CloudWatch logs, and remaining objects in the bucket.

The function paginates object listings, compares timezone-aware S3 timestamps with the UTC cutoff, and deletes in batches of at most 1,000. Run it only against a bucket where deletion is intended.

![Illustrative Assignment 2 workflow; not an AWS Console screenshot](screenshots/assignment2-s3-cleanup-workflow.svg)

## Assignment 3 — Find buckets without encryption configuration

### Setup and run

1. Use existing buckets or create test buckets with different default encryption settings.
2. Create the Lambda role with `s3:ListAllMyBuckets` and `s3:GetEncryptionConfiguration` on the bucket resources, plus CloudWatch Logs permissions. Some IAM policy setups may require `s3:GetBucketLocation` for account-wide bucket inspection.
3. Deploy `assignment3_unencrypted_s3_monitor/lambda_function.py` and invoke `{}`.
4. Review the returned `unencrypted_buckets` list and CloudWatch logs. Compare the result with each bucket's **Properties → Default encryption** setting.

This checks whether a bucket-level default encryption configuration exists. An absent configuration is reported. Access denied and other service errors are raised instead of being incorrectly reported as unencrypted. S3 encrypts new objects by default in modern AWS behavior; this check specifically reports the bucket configuration targeted by the assignment.

![Illustrative Assignment 3 workflow; not an AWS Console screenshot](screenshots/assignment3-s3-encryption-workflow.svg)

## Assignment 4 — Create and clean up EBS snapshots

### Setup and run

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
