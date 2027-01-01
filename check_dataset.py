#!/usr/bin/env python3
"""Convenience entry point: ``python3 check_dataset.py <dataset.jsonl>``.

Equivalent to ``python3 -m multilingual_dataset_checker``; kept so the tool
can be run straight from a cloned/downloaded folder without installing it.
"""

from multilingual_dataset_checker.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
