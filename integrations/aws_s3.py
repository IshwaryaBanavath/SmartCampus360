
import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError


def upload_file_to_s3(file_path, bucket_name, object_name=None):
    if not os.path.isfile(file_path):
        return {"success": False, "message": "File not found"}

    if not bucket_name:
        return {"success": False, "message": "S3 bucket name is missing"}

    if object_name is None:
        object_name = os.path.basename(file_path)

    try:
        s3 = boto3.client(
            "s3",
            region_name=os.getenv("AWS_DEFAULT_REGION")
        )

        s3.upload_file(file_path, bucket_name, object_name)

        return {
            "success": True,
            "message": "File uploaded to AWS S3 successfully",
            "object_name": object_name
        }

    except (BotoCoreError, ClientError) as error:
        return {
            "success": False,
            "message": str(error)
        }
