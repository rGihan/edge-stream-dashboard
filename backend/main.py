from fastapi import FastAPI, WebSocket
import boto3
import asyncio

app = FastAPI()

dynamodb = boto3.client(
    "dynamodb",
    endpoint_url="http://localstack:4566",
    region_name="ap-southeast-2",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

@app.get("/data")
def get_data():
    return dynamodb.scan(TableName="analytics")["Items"]

@app.websocket("/ws")
async def ws(ws: WebSocket):
    await ws.accept()
    while True:
        data = dynamodb.scan(TableName="analytics")["Items"]
        await ws.send_json(data)
        await asyncio.sleep(1)