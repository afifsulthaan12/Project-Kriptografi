"""Pengelolaan berkas unggahan (sementara) dan hasil unduhan."""
import re
import time
import uuid
from pathlib import Path

ID_RE = re.compile(r"^[0-9a-f]{32}$")
MAX_AGE_SECONDS = 3600


def safe_name(name: str, default: str = "file") -> str:
    name = Path(name or default).name
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return name[:100] or default


class FileManager:
    def __init__(self, upload_dir: Path, output_dir: Path):
        self.upload_dir, self.output_dir = Path(upload_dir), Path(output_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_upload(self, data: bytes, filename: str) -> Path:
        path = self.upload_dir / f"{uuid.uuid4().hex}__{safe_name(filename)}"
        path.write_bytes(data)
        return path

    def save_output(self, data: bytes, filename: str) -> str:
        file_id = uuid.uuid4().hex
        (self.output_dir / f"{file_id}__{safe_name(filename, 'hasil.bin')}").write_bytes(data)
        return file_id

    def get_output(self, file_id: str):
        """Kembalikan (path, nama_unduhan) atau None."""
        if not ID_RE.match(file_id or ""):
            return None
        for p in self.output_dir.glob(f"{file_id}__*"):
            return p, p.name.split("__", 1)[1]
        return None

    def delete_output(self, file_id: str) -> bool:
        found = self.get_output(file_id)
        if found:
            found[0].unlink(missing_ok=True)
        return bool(found)

    def cleanup(self, max_age: int = MAX_AGE_SECONDS) -> int:
        now, removed = time.time(), 0
        for folder in (self.upload_dir, self.output_dir):
            for p in folder.iterdir():
                if p.name != ".gitkeep" and p.is_file() and now - p.stat().st_mtime > max_age:
                    p.unlink(missing_ok=True)
                    removed += 1
        return removed
