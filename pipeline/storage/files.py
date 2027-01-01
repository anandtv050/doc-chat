"""Where the uploaded PDFs live: S3-compatible object storage, or a local folder in development.

A file's name is its document id, which is random and says nothing about the user.
Who may read it is decided by the caller, from the database.
"""
import shutil
from collections.abc import Iterator
from pathlib import Path
from typing import BinaryIO

from pipeline import config

CHUNK_BYTES = 64 * 1024
LOCAL_DIR = Path(__file__).resolve().parents[2] / "data" / "uploads"


def file_name(document_id) -> str:
    return f"{document_id}.pdf"


class LocalStorage:
    def __init__(self, folder: Path):
        self.folder = folder

    def save(self, name: str, source: BinaryIO):
        self.folder.mkdir(parents=True, exist_ok=True)
        with open(self.folder / name, "wb") as target:
            shutil.copyfileobj(source, target, CHUNK_BYTES)

    def open(self, name: str) -> tuple[int, Iterator[bytes]] | None:
        """(size, the bytes in pieces), or None if there is no such file."""
        path = self.folder / name
        if not path.is_file():
            return None

        def pieces():
            with open(path, "rb") as source:
                while piece := source.read(CHUNK_BYTES):
                    yield piece

        return path.stat().st_size, pieces()

    def delete(self, name: str):
        (self.folder / name).unlink(missing_ok=True)


class S3Storage:
    def __init__(self):
        import boto3  # only here: it costs memory that development does not need to spend
        from boto3.s3.transfer import TransferConfig
        from botocore.config import Config

        self.bucket = config.S3_BUCKET
        # Upload parts one at a time, so a large file is not held in memory several times over.
        self.transfer = TransferConfig(use_threads=False)
        self.client = boto3.client(
            "s3",
            endpoint_url=config.AWS_ENDPOINT_URL_S3,
            region_name=config.AWS_REGION or None,
            aws_access_key_id=config.AWS_ACCESS_KEY_ID or None,
            aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY or None,
            config=Config(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
                # "standard" waits longer before each retry, including on 503 SlowDown.
                retries={"mode": "standard", "max_attempts": 5},
                # Other S3-compatible services may not accept the checksums newer boto3 adds.
                request_checksum_calculation="when_required",
                response_checksum_validation="when_required",
            ),
        )

    def save(self, name: str, source: BinaryIO):
        self.client.upload_fileobj(source, self.bucket, name, Config=self.transfer,
                                   ExtraArgs={"ContentType": "application/pdf"})

    def open(self, name: str) -> tuple[int, Iterator[bytes]] | None:
        try:
            found = self.client.get_object(Bucket=self.bucket, Key=name)
        except self.client.exceptions.NoSuchKey:
            return None
        return found["ContentLength"], found["Body"].iter_chunks(CHUNK_BYTES)

    def delete(self, name: str):
        self.client.delete_object(Bucket=self.bucket, Key=name)


def _choose():
    if config.AWS_ENDPOINT_URL_S3 and config.S3_BUCKET:
        return S3Storage()
    return LocalStorage(LOCAL_DIR)


storage = _choose()
