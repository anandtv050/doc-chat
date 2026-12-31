"""Runs the parser in a separate process with a time limit."""
import json
import os
import subprocess
import sys
from pathlib import Path

from pipeline.schemas import Page

ROOT = Path(__file__).resolve().parents[2]
# What Python needs to start. Database and API keys stay out of the parser's environment.
PASSED_ON = ("PATH", "SYSTEMROOT", "TEMP", "TMP", "HOME", "LANG")


class Rejected(Exception):
    """A file we will not read. The message is shown to the user."""


TOO_SLOW = "This file took too long to read. Try a smaller one."


def parse_pdf(path: str, document_id: str, max_pages: int | None, timeout: float) -> list[Page]:
    command = [sys.executable, "-m", "pipeline.ingestion.parse_worker",
               str(Path(path).resolve()), document_id, str(max_pages or 0)]
    env = {name: os.environ[name] for name in PASSED_ON if name in os.environ}
    try:
        done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:  # run() has already killed it
        raise Rejected(TOO_SLOW) from e
    if done.returncode != 0:
        raise Rejected("This file is damaged or is not a real PDF.")
    result = json.loads(done.stdout)
    if "rejected" in result:
        raise Rejected(result["rejected"])
    return [Page(**page) for page in result["pages"]]
