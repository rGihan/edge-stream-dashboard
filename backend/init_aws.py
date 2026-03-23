import boto3
import time
from botocore.exceptions import ClientError

endpoint = "http://localstack:4566"

kinesis = boto3.client(
    "kinesis",
    endpoint_url=endpoint,
    region_name="ap-southeast-2",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)
dynamodb = boto3.client(
    "dynamodb",
    endpoint_url=endpoint,
    region_name="ap-southeast-2",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

for _ in range(30):
    try:
        kinesis.list_streams()
        break
    except Exception:
        time.sleep(1)

try:
    kinesis.create_stream(StreamName="events", ShardCount=1)
except ClientError as error:
    if error.response["Error"]["Code"] != "ResourceInUseException":
        raise

try:
    dynamodb.create_table(
        TableName="analytics",
        KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST"
    )
except ClientError as error:
    if error.response["Error"]["Code"] != "ResourceInUseException":
        raise