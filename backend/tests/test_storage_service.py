from unittest.mock import MagicMock, patch

from app.services.storage_service import StorageService


def test_build_object_path():
    path = StorageService.build_object_path("proj-1", "file-1", "report.pdf")
    assert path == "projects/proj-1/file-1/report.pdf"


def test_build_object_path_sanitizes_slashes():
    path = StorageService.build_object_path("proj-1", "file-1", "bad/name.pdf")
    assert path == "projects/proj-1/file-1/bad_name.pdf"


def test_compute_sha256():
    data = StorageService.bytes_io(b"hello")
    assert StorageService.compute_sha256(data) == (
        "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    )


@patch("app.services.storage_service.Minio")
def test_check_health_success(mock_minio_cls):
    client = MagicMock()
    client.bucket_exists.return_value = True
    mock_minio_cls.return_value = client

    service = StorageService()
    assert service.check_health() is True


@patch("app.services.storage_service.Minio")
def test_check_health_creates_missing_bucket(mock_minio_cls):
    client = MagicMock()
    client.bucket_exists.return_value = False
    mock_minio_cls.return_value = client

    service = StorageService()
    assert service.check_health() is True
    client.make_bucket.assert_called_once()
