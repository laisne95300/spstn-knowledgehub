from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

TEST_ROOT = Path(tempfile.mkdtemp(prefix="spstn_tests_"))

os.environ["SPSTN_DATABASE_URL"] = (
    f"sqlite:///{(TEST_ROOT / 'spstn_test.db').as_posix()}"
)

os.environ["SPSTN_STORAGE_DIR"] = str(TEST_ROOT / "storage")

os.environ["SPSTN_SECRET_KEY"] = (
    "spstn-tests-secret-key-with-more-than-32-bytes"
)