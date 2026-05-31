import hashlib
import io
import uuid
from typing import BinaryIO

from minio import Minio
from minio.error import S3Error

from app.core.config.settings import settings
from app.core.logging.setup import get_logger

logger = get_logger(__name__)


class StorageService:
    def __init__(self) -> None:
        self._client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
        self._bucket = settings.minio_bucket

    def ensure_bucket(self) -> None:
        if not self._client.bucket_exists(self._bucket):
            self._client.make_bucket(self._bucket)
            logger.info("Created MinIO bucket: %s", self._bucket)

    def check_health(self) -> bool:
        """Verify MinIO connectivity and bucket availability."""
        try:
            if not self._client.bucket_exists(self._bucket):
                self.ensure_bucket()
            return True
        except S3Error:
            logger.exception("MinIO health check failed for bucket: %s", self._bucket)
            return False

    @staticmethod
    def compute_sha256(file_obj: BinaryIO) -> str:
        file_obj.seek(0)
        digest = hashlib.sha256()
        while chunk := file_obj.read(8192):
            digest.update(chunk)
        file_obj.seek(0)
        return digest.hexdigest()

    def upload_file(
        self,
        file_obj: BinaryIO,
        object_name: str,
        content_type: str,
        file_size: int,
    ) -> str:
        self.ensure_bucket()
        try:
            self._client.put_object(
                self._bucket,
                object_name,
                file_obj,
                length=file_size,
                content_type=content_type,
            )
            return object_name
        except S3Error as exc:
            logger.exception("Failed to upload file to MinIO: %s", object_name)
            raise RuntimeError(f"Storage upload failed: {exc}") from exc

    def download_file(self, object_name: str) -> bytes:
        try:
            response = self._client.get_object(self._bucket, object_name)
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as exc:
            logger.exception("Failed to download file from MinIO: %s", object_name)
            raise RuntimeError(f"Storage download failed: {exc}") from exc

    def delete_file(self, object_name: str) -> None:
        try:
            self._client.remove_object(self._bucket, object_name)
        except S3Error as exc:
            logger.exception("Failed to delete file from MinIO: %s", object_name)
            raise RuntimeError(f"Storage delete failed: {exc}") from exc

    @staticmethod
    def build_object_path(project_id: str, file_id: str, filename: str) -> str:
        safe_name = filename.replace("/", "_")
        return f"projects/{project_id}/{file_id}/{safe_name}"

    @staticmethod
    def bytes_io(data: bytes) -> io.BytesIO:
        return io.BytesIO(data)
