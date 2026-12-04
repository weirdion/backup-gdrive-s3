import json

import boto3
import pytest
from botocore.exceptions import ClientError
from botocore.stub import Stubber

from secret_manager import get_drive_token, save_drive_token

SECRET_ID = "arn:aws:secretsmanager:us-east-1:000000000000:secret:test"
TOKEN = {"access_token": "access", "refresh_token": "refresh", "expires_in": 3599}


@pytest.fixture
def stubbed():
    client = boto3.client(
        "secretsmanager",
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    with Stubber(client) as stubber:
        yield client, stubber
        stubber.assert_no_pending_responses()


def test_get_reads_the_json_secret(stubbed):
    client, stubber = stubbed
    stubber.add_response(
        "get_secret_value", {"SecretString": json.dumps(TOKEN)}, {"SecretId": SECRET_ID}
    )

    assert get_drive_token(client, SECRET_ID) == TOKEN


def test_save_writes_the_token_as_json_with_update_secret(stubbed):
    # UpdateSecret, because the CI role is not granted PutSecretValue.
    client, stubber = stubbed
    stubber.add_response(
        "update_secret", {}, {"SecretId": SECRET_ID, "SecretString": json.dumps(TOKEN)}
    )

    save_drive_token(client, SECRET_ID, TOKEN)


def test_save_failure_is_raised_with_a_readable_note(stubbed):
    client, stubber = stubbed
    stubber.add_client_error("update_secret", "AccessDeniedException")

    with pytest.raises(ClientError) as raised:
        save_drive_token(client, SECRET_ID, TOKEN)
    assert "Couldn't save the refreshed Drive token" in raised.value.__notes__[0]


def test_get_rejects_a_secret_that_is_not_key_value_pairs(stubbed):
    client, stubber = stubbed
    stubber.add_response("get_secret_value", {"SecretString": '"just a string"'})

    with pytest.raises(ValueError):
        get_drive_token(client, SECRET_ID)
