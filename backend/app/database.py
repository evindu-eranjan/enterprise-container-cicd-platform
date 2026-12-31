import os
import boto3


def get_table():
    dynamodb = boto3.resource(
        "dynamodb",
        region_name=os.getenv("AWS_REGION", "ap-southeast-1")
    )

    return dynamodb.Table(
        os.getenv("TABLE_NAME", "enterprise-support-tickets")
    )
