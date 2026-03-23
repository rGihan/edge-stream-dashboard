import boto3, json, time, random, uuid
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from botocore.exceptions import ClientError

FPS = 15
BATCH_INTERVAL_SEC = 6

kinesis = boto3.client(
    "kinesis",
    endpoint_url="http://localstack:4566",
    region_name="ap-southeast-2",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

executor = ThreadPoolExecutor(max_workers=1)

buffer = []


def wait_for_stream(stream_name, retries=30, delay=1):
    for _ in range(retries):
        try:
            kinesis.describe_stream(StreamName=stream_name)
            return
        except ClientError as error:
            if error.response["Error"]["Code"] != "ResourceNotFoundException":
                raise
            time.sleep(delay)
    raise RuntimeError(f"Kinesis stream '{stream_name}' was not created in time")

def send_batch(batch):
    records = [
        {
            "Data": json.dumps(x),
            "PartitionKey": str(uuid.uuid4())
        } for x in batch
    ]
    for _ in range(5):
        try:
            kinesis.put_records(StreamName="events", Records=records)
            return
        except ClientError as error:
            if error.response["Error"]["Code"] != "ResourceNotFoundException":
                raise
            time.sleep(1)


wait_for_stream("events")

while True:
    # simulate 1 frame
    data = {
        "datetime": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "device": "cam-1",
        "object_counts": {
            "person": random.randint(0, 5),
            "car": random.randint(0, 3)
        },
        "belt_state": random.choice([0, 1])
    }

    buffer.append(data)

    # every second aggregation (simulate your logic)
    if len(buffer) >= FPS:
        second_summary = {
            "datetime": buffer[-1]["datetime"],
            "device": "cam-1",
            "object_counts": {
                "person": sum(x["object_counts"]["person"] for x in buffer),
                "car": sum(x["object_counts"]["car"] for x in buffer),
            },
            "belt_state": buffer[-1]["belt_state"]
        }

        buffer.clear()

        send_batch([second_summary])

    time.sleep(1 / FPS)