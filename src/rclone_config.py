"""The rclone config file: built from the stored Drive token, read back after the sync."""

import json
from configparser import ConfigParser
from pathlib import Path

CONFIG_PATH = Path(".rclone.conf")

# Remote names are part of the sync command (`rclone sync GDrive: AWSS3:<bucket>/...`).
S3_REMOTE = "AWSS3"
DRIVE_REMOTE = "GDrive"

DEFAULTS: dict[str, dict[str, str]] = {
    S3_REMOTE: {
        "type": "s3",
        "provider": "AWS",
        "region": "us-east-1",
        # credentials come from the environment (the CI job's web identity role)
        "env_auth": "true",
        "acl": "private",
        "storage_class": "GLACIER_IR",
        "bucket_acl": "private",
        "sse_customer_algorithm": "",
    },
    DRIVE_REMOTE: {
        "type": "drive",
        "scope": "drive.readonly",
        "team_drive": "",
    },
}


class TokenUnavailable(Exception):
    """The config file holds no token worth saving."""


def _parser() -> ConfigParser:
    # No interpolation: a '%' in a token must be read as-is, not as a reference.
    return ConfigParser(interpolation=None)


def write_config(token: dict, path: Path = CONFIG_PATH) -> None:
    """
    Write the rclone config with the given Drive token.

    Values already in an existing file win over the defaults, so a local .rclone.conf can
    override settings; anything rclone added to the file is kept. The token is stored
    exactly as given: rclone owns its fields.
    """
    config = _parser()
    config.read(path)
    for section, defaults in DEFAULTS.items():
        if not config.has_section(section):
            config.add_section(section)
        for key, value in defaults.items():
            if not config.has_option(section, key):
                config.set(section, key, value)
    config.set(DRIVE_REMOTE, "token", json.dumps(token))

    with path.open("w", encoding="utf-8") as f:
        config.write(f)


def read_token(path: Path = CONFIG_PATH) -> dict:
    """The Drive token from the config file. Raises TokenUnavailable if it can't be saved."""
    if not path.exists():
        raise TokenUnavailable(f"{path} not found")

    config = _parser()
    config.read(path)
    raw = config.get(DRIVE_REMOTE, "token", fallback=None)
    if raw is None:
        raise TokenUnavailable(f"no token in {path}")
    try:
        token = json.loads(raw)
    except json.JSONDecodeError:
        raise TokenUnavailable(f"the token in {path} is not valid JSON") from None
    if not isinstance(token, dict) or not token.get("refresh_token"):
        raise TokenUnavailable(f"no refresh token in {path}")
    return token
