"""The Drive token's home between runs: a JSON key-value secret in Secrets Manager."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from botocore.exceptions import ClientError

if TYPE_CHECKING:
    from types_boto3_secretsmanager.client import SecretsManagerClient


def get_drive_token(client: SecretsManagerClient, secret_id: str) -> dict:
    """The stored Drive token. `secret_id` is the secret's name or ARN."""
    try:
        response = client.get_secret_value(SecretId=secret_id)
    except ClientError as err:
        err.add_note("Couldn't read the Drive token from Secrets Manager.")
        raise
    token = json.loads(response["SecretString"])
    if not isinstance(token, dict):
        raise ValueError("The Drive token secret is not a JSON object of key-value pairs.")
    return token


def save_drive_token(client: SecretsManagerClient, secret_id: str, token: dict) -> None:
    """
    Replace the stored Drive token.

    Uses UpdateSecret, not PutSecretValue: the CI role is granted only GetSecretValue and
    UpdateSecret (cloud-infra-foundation), so switching needs a role change there first.
    """
    try:
        client.update_secret(SecretId=secret_id, SecretString=json.dumps(token))
    except ClientError as err:
        err.add_note("Couldn't save the refreshed Drive token to Secrets Manager.")
        raise
    print("Saved the refreshed Drive token.")
