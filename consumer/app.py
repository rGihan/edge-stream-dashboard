import boto3, json, time, uuid
from botocore.exceptions import ClientError

kinesis = boto3.client(
    "kinesis",
    endpoint_url="http://localstack:4566",
    region_name="ap-southeast-2",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)
dynamodb = boto3.client(
    "dynamodb",
    endpoint_url="http://localstack:4566",
    region_name="ap-southeast-2",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

for _ in range(30):
    try:
        stream = kinesis.describe_stream(StreamName="events")
        break
    except ClientError as error:
        if error.response["Error"]["Code"] != "ResourceNotFoundException":
            raise
        time.sleep(1)
else:
    raise RuntimeError("Kinesis stream 'events' was not created in time")

shard_id = stream['StreamDescription']['Shards'][0]['ShardId']

shard_it = kinesis.get_shard_iterator(
    StreamName="events",
    ShardId=shard_id,
    ShardIteratorType="LATEST"
)["ShardIterator"]

def process(event):
    total = sum(event["object_counts"].values())
    return {
        "id": str(uuid.uuid4()),
        "timestamp": event["datetime"],
        "device": event["device"],
        "total": total,
        "belt": event["belt_state"] == 1,
        "anomaly": total > 20
    }

while True:
    out = kinesis.get_records(ShardIterator=shard_it, Limit=10)

    for r in out["Records"]:
        event = json.loads(r["Data"])
        result = process(event)

        dynamodb.put_item(
            TableName="analytics",
            Item={
                "id": {"S": result["id"]},
                "timestamp": {"S": result["timestamp"]},
                "device": {"S": result["device"]},
                "total": {"N": str(result["total"])},
                "belt": {"BOOL": result["belt"]},
                "anomaly": {"BOOL": result["anomaly"]}
            }
        )

    shard_it = out["NextShardIterator"]
    time.sleep(1)