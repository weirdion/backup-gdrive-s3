from __future__ import annotations

import argparse
import os
from typing import TYPE_CHECKING

import boto3

from rclone_config import TokenUnavailable, read_token, write_config
from secret_manager import get_drive_token, save_drive_token

if TYPE_CHECKING:
    from types_boto3_secretsmanager.client import SecretsManagerClient


def _init_secrets_manager_client() -> SecretsManagerClient:
    return boto3.client("secretsmanager", region_name="us-east-1")


def setup() -> None:
    """Write the rclone config with the Drive token from Secrets Manager."""
    secrets_manager = _init_secrets_manager_client()
    token = get_drive_token(secrets_manager, os.environ["AWS_SECRET_ARN"])
    if not token.get("refresh_token"):
        raise SystemExit("The stored Drive token has no refresh token; re-authorise Drive.")
    write_config(token)


def clean() -> None:
    """
    Save the token rclone refreshed during the sync back to Secrets Manager.

    Runs even when setup or the sync failed. If the config holds no usable token, exit
    without saving: overwriting the only stored token with an empty one would stop every
    later run until Drive is re-authorised by hand.
    """
    try:
        token = read_token()
    except TokenUnavailable as err:
        raise SystemExit(f"{err}; keeping the stored token.") from None

    secrets_manager = _init_secrets_manager_client()
    save_drive_token(secrets_manager, os.environ["AWS_SECRET_ARN"], token)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Manage app token")
    parser.add_argument("choice", nargs="?", choices=["setup", "clean"], default=None)
    args = parser.parse_args()

    if args.choice == "setup":
        setup()
    elif args.choice == "clean":
        clean()
    else:
        print("Please provide a choice: 'setup' or 'clean'.")
