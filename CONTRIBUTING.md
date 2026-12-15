# Contributing to vroker

Thank you for contributing to `vroker` (`VROKER.md`).

## Requirements
1. **Apache-2.0 License:** All contributions are submitted under the Apache-2.0 License (Section 5 of `LICENSE`).
2. **DCO Sign-Off:** Every commit MUST include `Signed-off-by: Name <email>` (`git commit -s`).
3. **Zero Private Leaks:** Never include private domains, private IPs, API keys, or personal data.
4. **Zero-Dependency Core:** Keep `src/vroker/` runnable on Python 3.11+ standard library.

## Local Checks
```bash
PYTHONPATH=src python3 -m vroker.cli validate
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
