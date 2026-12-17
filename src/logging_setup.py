""" For logging for each run"""

from __future__ import annotations

import logging
from pathlib import Path

def configure_logging(log_dir:Path)->None:
    log_dir.mkdir(parents=True,exist_ok=True)
    log_file=log_dir/"workflow.log"

    root=logging.getLogger()
    root.setLevel(logging.INFO)
    root.handlers.clear()

    formatter=logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")

    console=logging.StreamHandler()
    console.setFormatter(formatter)
    file_handler=logging.FileHandler(log_file,encoding="utf-8")
    file_handler.setFormatter(formatter)

    root.addHandler(console)
    root.addHandler(file_handler)

