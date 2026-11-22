from __future__ import annotations

from typing import TYPE_CHECKING

from ...env import load_environment
from ..resource import CloudResource

if TYPE_CHECKING:
    from botocore.client import BaseClient


class S3Resource(CloudResource["BaseClient"]):
    """Lazily created boto3 S3 client for direct programmatic operations."""

    def __init__(
        self
    ) -> None:
        super().__init__()
        env = load_environment()
        self.region_name = env.get("AWS_REGION") or env.get("AWS_DEFAULT_REGION")
        self.aws_access_key_id = env.get("AWS_ACCESS_KEY_ID")
        self.aws_secret_access_key =  env.get("AWS_SECRET_ACCESS_KEY")

    def create_client(self) -> BaseClient:
        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError(
                "S3 access requires boto3. Install it with `pip install boto3`."
            ) from exc

        # if not self.region_name or not self.aws_access_key_id or not self.aws_secret_access_key:
        #     raise ValueError(
        #         "AWS credentials are not configured"
        #     )

        client_options = {
            "region_name": self.region_name,
            "aws_access_key_id": self.aws_access_key_id,
            "aws_secret_access_key": self.aws_secret_access_key,
        }
        return boto3.client(
            "s3",
            **{key: value for key, value in client_options.items() if value is not None},
        )
