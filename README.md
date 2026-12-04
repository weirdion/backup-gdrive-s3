Backup scripts for syncing Google Drive to S3 Glacier IR
---

This project uses [rclone](https://github.com/rclone/rclone) for all sync operations, with some python scripts to set up configuration and access.

The sync runs weekly as a scheduled GitLab CI pipeline ([`.gitlab-ci.yml`](.gitlab-ci.yml)).

## Architecture overview

![Overview](docs/backup-gdrive-s3.jpg)

## Setting up

### RClone - Google Drive

RClone Google Drive documentation - [link](https://rclone.org/drive/).

We are only reading from Google Drive, so we only need `drive.readonly`.

Once we run `rclone config` for Google Drive, the output is in the format

```toml
[GDrive]
type = "drive"
scope = "drive.readonly"
token = {"access_token":"ABCD","token_type":"Bearer","refresh_token":"XYZ","expiry":"2024-05-24T13:57:58.955387075Z"}
```

The token is stored as key-value pairs in AWS Secrets Manager, retrieved during runtime and updated in-place.

### AWS

AWS is used to archive all the documents from Google Drive. There are three components we need to set up:

#### 1. Secrets Manager

The Google Drive token is stored as key-value pairs in Secrets Manager. The secret's ARN is the protected, masked CI/CD variable `AWS_SECRET_ARN`.

[Secrets Manager Pricing](https://aws.amazon.com/secrets-manager/pricing/) : $0.40/month + $0.05 per 10,000 API Calls = $0.45/month

#### 2. S3 Bucket

A private S3 Bucket is used to archive all the documents. The configuration uses [Glacier Instant Retrieval](https://aws.amazon.com/s3/storage-classes/glacier/instant-retrieval/),
with the assumption that the data is largely for cold storage but might be needed at a moment's notice.

[S3 Pricing](https://aws.amazon.com/s3/pricing/?nc=sn&loc=4):

Storage
 - Storage Costs: $0.004 per GB
 - Data Transfer IN from internet: $0.00 per GB
 - PUT request: $0.02 per 1000 requests

Retrieval
 - Data Transfer OUT to internet: $0.09 per GB
 - GET request: $0.01 per 1000 requests
 - Data retrieval: $0.03 per GB

#### 3. IAM Role

We need a role that is able to read and write to the S3 bucket we are using, for syncing,
and to read and update the Secrets Manager secret holding the Google Drive token.

The CI job assumes it through GitLab OIDC (`id_tokens`, audience `https://gitlab.com`). Its trust
allows only this project's protected `main`, in scheduled or manually run (`web`) pipelines. Its
ARN is the protected, masked CI/CD variable `AWS_ROLE_ARN`.

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "s3:ListBucket",
                "s3:DeleteObject",
                "s3:GetObject",
                "s3:PutObject",
                "s3:PutObjectAcl"
            ],
            "Resource": [
                "arn:aws:s3:::my-backup-bucket/*",
                "arn:aws:s3:::my-backup-bucket"
            ]
        },
        {
            "Effect": "Allow",
            "Action": [
                "secretsmanager:GetSecretValue",
                "secretsmanager:UpdateSecret"
            ],
            "Resource": "arn:aws:secretsmanager:us-east-1:012345679:secret:MY-SECRET"
        }
    ]
}
```

## Running the sync

- **Weekly:** a pipeline schedule on `main`, Saturdays at 10:15 UTC, runs the `sync` job.
  GitLab keeps schedules in the project's settings (Build → Pipeline schedules), not in
  `.gitlab-ci.yml`; the file only limits `sync` to scheduled and manual pipelines.
- **By hand:** Build → Pipelines → Run pipeline, on `main`. Set `DRY_RUN` to `true` to see what
  rclone would copy and delete without changing the bucket. An API-triggered pipeline is refused
  by AWS.
- **What the job log shows:** counts only (files transferred, checked, deleted, errors), never
  file names. The full rclone log, which does name files, is kept as the job's artifact for 30
  days, downloadable by project members only.
- **The token round-trip:** the job reads the Drive token from Secrets Manager, rclone refreshes
  it during the sync, and the job saves it back, even when the sync fails. It never saves an
  empty or unreadable token.

## Development

Requires [uv](https://docs.astral.sh/uv/). `make install`, then `make lint`, `make lint-ci`
(ruff and mypy) and `make test`.
