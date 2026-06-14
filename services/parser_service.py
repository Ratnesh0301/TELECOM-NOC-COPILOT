import re


class LogParser:

    ERROR_PATTERN = re.compile(r"error|critical|failed", re.I)

    WARNING_PATTERN = re.compile(r"warning", re.I)

    @classmethod
    def count_errors(cls, logs: list[str]) -> int:

        return sum(
            1 for line in logs
            if cls.ERROR_PATTERN.search(line)
        )

    @classmethod
    def count_warnings(cls, logs: list[str]) -> int:

        return sum(
            1 for line in logs
            if cls.WARNING_PATTERN.search(line)
        )