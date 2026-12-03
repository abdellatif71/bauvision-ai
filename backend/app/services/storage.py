from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import get_settings


class StorageService:
    def __init__(self, base_dir: str | Path | None = None) -> None:
        configured_root = Path(base_dir) if base_dir is not None else Path(get_settings().UPLOAD_PATH)
        if not configured_root.is_absolute():
            configured_root = (Path.cwd() / configured_root).resolve()
        self.base_dir = configured_root.resolve()
        self.images_dir = self.base_dir / "images"
        self.images_dir.mkdir(parents=True, exist_ok=True)

    def save_upload(self, file: UploadFile) -> Path:
        original_name = file.filename or "upload"
        suffix = Path(original_name).suffix.lower() or ".bin"
        stored_name = f"{uuid4()}{suffix}"
        target_path = self.images_dir / stored_name

        with target_path.open("wb") as handle:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)

        return target_path

    def delete_file(self, file_path: str | Path) -> None:
        target = Path(file_path)
        if target.exists():
            target.unlink()
