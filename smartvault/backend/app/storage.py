import os, boto3
from flask import current_app

def put_file(key, data, content_type):
    if current_app.config["STORAGE_MODE"] == "s3":
        bucket = current_app.config["S3_BUCKET"]
        if not bucket: raise RuntimeError("S3_BUCKET is required in S3 mode")
        boto3.client("s3", region_name=current_app.config["AWS_REGION"]).put_object(
            Bucket=bucket, Key=key, Body=data, ContentType=content_type or "application/octet-stream",
            ServerSideEncryption="AES256")
    else:
        folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, key), "wb") as f: f.write(data)

def get_file(key):
    if current_app.config["STORAGE_MODE"] == "s3":
        bucket = current_app.config["S3_BUCKET"]
        obj = boto3.client("s3", region_name=current_app.config["AWS_REGION"]).get_object(Bucket=bucket, Key=key)
        return obj["Body"].read()
    with open(os.path.join(current_app.config["UPLOAD_FOLDER"], key), "rb") as f: return f.read()

def delete_file(key):
    if current_app.config["STORAGE_MODE"] == "s3":
        boto3.client("s3", region_name=current_app.config["AWS_REGION"]).delete_object(Bucket=current_app.config["S3_BUCKET"], Key=key)
    else:
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], key)
        if os.path.exists(path): os.remove(path)
