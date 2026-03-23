FROM python:3.10
WORKDIR /app
COPY . .
RUN pip install fastapi "uvicorn[standard]" boto3
CMD ["bash", "-c", "python init_aws.py && uvicorn main:app --host 0.0.0.0 --port 8000"]