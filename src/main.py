import argparse
import json
import os

import boto3

from rclone_config import GDriveToken, RCloneConfig
from secret_manager import get_secrets, update_secrets


def _init_secrets_manager_client():
    # Initialize the AWS Secrets Manager client
    session = boto3.session.Session()
    client = session.client(service_name="secretsmanager", region_name="us-east-1")
    return client


def setup():
    # Retrieve credentials from AWS Secrets Manager
    secrets_manager = _init_secrets_manager_client()
    secrets_dict = get_secrets(secrets_manager, os.environ["SECRET_NAME"])

    # Write credentials to an INI file
    rclone_config = RCloneConfig()
    # load from file or get default values
    rclone_config.load_from_file()

    # inject secrets into the config
    rclone_config.update_gdrive_token(GDriveToken(**secrets_dict))

    # save to .rclone.conf
    rclone_config.save_to_file()


def _refreshed_token(rclone_config: RCloneConfig) -> dict:
    """
    The token rclone left in the config file, or exit without returning one.

    clean() runs even when setup or the sync failed. Without these checks a missing file
    falls back to the empty default token, and saving that would overwrite the only stored
    token, stopping every later run until Drive is re-authorised by hand.
    """
    if not rclone_config.file_path.exists():
        raise SystemExit(f"{rclone_config.file_path} not found; keeping the stored token.")

    rclone_config.load_from_file()
    token = rclone_config.gdrive["token"]
    if isinstance(token, str):
        try:
            token = json.loads(token)
        except json.JSONDecodeError:
            raise SystemExit(
                "Token in the rclone config is not valid JSON; keeping the stored token."
            ) from None

    if not isinstance(token, dict) or not token.get("refresh_token"):
        raise SystemExit("No refresh token in the rclone config; keeping the stored token.")
    return token


def clean():
    # rclone refreshes the token during the run; save that copy for the next run
    token = _refreshed_token(RCloneConfig())

    secrets_manager = _init_secrets_manager_client()
    update_secrets(secrets_manager, os.environ["SECRET_NAME"], token)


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
