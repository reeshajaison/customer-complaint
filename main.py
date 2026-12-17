"""Run the complaint batch: ingest, extract, email, summary, and CSV report."""

from __future__ import annotations

import argparse
import logging
import sys

from src.config import load_settings
from src.llm import LLMClient
from src.logging_setup import configure_logging
from src.report import write_report
from src.workflow import process_batch

logger = logging.getLogger("complaint_workflow.main")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Process customer complaint files into a case, an email, and a summary."
    )
    parser.add_argument("--data-dir", help="Folder of complaint files. Defaults to data/.")
    parser.add_argument("--output-dir", help="Folder for JSON, emails, summaries, and the CSV.")
    parser.add_argument("--provider", choices=["openai", "gemini"], help="Model provider.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = load_settings(
            data_dir=args.data_dir,
            output_dir=args.output_dir,
            provider=args.provider,
        )
    except Exception as exc:
        print(exc, file=sys.stderr)
        return 1

    configure_logging(settings.log_dir)
    logger.info(
        "Starting batch provider=%s model=%s data=%s output=%s",
        settings.provider,
        settings.model,
        settings.data_dir,
        settings.output_dir,
    )
    try:
        client = LLMClient(settings.provider, settings.model)
        results = process_batch(client, settings.data_dir, settings.output_dir)
        report_path = write_report(results, settings.output_dir)
    except Exception as exc:
        logger.error("%s", exc)
        return 1

    succeeded = sum(1 for result in results if result.status == "success")
    failed = len(results) - succeeded
    logger.info(
        "Finished %s file(s): %s succeeded, %s failed. Report: %s",
        len(results),
        succeeded,
        failed,
        report_path,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
