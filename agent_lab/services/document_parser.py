import logging
import os
import subprocess
import sys

PARSE_TIMEOUT_SECONDS = 60
PARSED_OUTPUT_MAX_BYTES = 10 * 1024 * 1024

logger = logging.getLogger(__name__)


class DocumentParseError(Exception):
    pass


def parse_document(file_path: str, timeout_seconds: int = PARSE_TIMEOUT_SECONDS) -> str:
    try:
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__), file_path],
            capture_output=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        raise DocumentParseError(f"parser timed out after {timeout_seconds}s")
    if result.returncode != 0:
        logger.warning(
            "document parser failed: %s", result.stderr.decode("utf-8", "replace")
        )
        raise DocumentParseError(f"parser exited with code {result.returncode}")
    return result.stdout.decode("utf-8", errors="replace")


def _prefer_oom_kill() -> None:
    # under memory pressure the kernel kills the parser, not the API process
    try:
        with open("/proc/self/oom_score_adj", "w") as f:
            f.write("1000")
    except OSError:
        pass


def main(argv: list[str]) -> None:
    _prefer_oom_kill()
    from markitdown import MarkItDown

    text = MarkItDown().convert(argv[1]).text_content
    sys.stdout.buffer.write(text.encode("utf-8")[:PARSED_OUTPUT_MAX_BYTES])


if __name__ == "__main__":
    main(sys.argv)
