from pathlib import Path
from datetime import datetime
import uuid


def unique_output_path(directory: Path, name: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    stem = Path(name).stem
    return directory / f"{stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
