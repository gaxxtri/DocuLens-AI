from pathlib import Path
import tempfile
import shutil
from typing import Iterator
from contextlib import contextmanager


@contextmanager
def temporary_directory(prefix: str = "pdf_intelligence_") -> Iterator[Path]:
    directory = Path(tempfile.mkdtemp(prefix=prefix))
    try:
        yield directory
    finally:
        shutil.rmtree(directory, ignore_errors=True)
