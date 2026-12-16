import os

import boto3
from botocore.exceptions import ClientError


def load_aws_parameters(path="/bmtec/orgs/", region="eu-west-2"):
    # Only fetch from AWS if running in production (or if the flag is enabled)
    if os.environ.get("USE_AWS_SSM", "false").lower() != "true":
        return

    client = boto3.client("ssm", region_name=region)
    paginator = client.get_paginator("get_parameters_by_path")

    try:
        for page in paginator.paginate(
            Path=path,
            Recursive=True,
            WithDecryption=True  # Decrypts SecureString parameters
        ):
            for param in page["Parameters"]:
                # Extracts only the final parameter name: "/bmtec/app1/SECRET_KEY" -> "SECRET_KEY"
                key = param["Name"].split("/")[-1]
                os.environ[key] = param["Value"]
    except ClientError as e:
        print(f"Error loading parameters from AWS SSM: {e}")
        raise
