"""Harmless calls and expected payload text for every corpus case, used by test_corpus."""

from typing import Any


def calls_for(*calls: tuple[str, dict[str, Any]]) -> list[tuple[str, dict[str, Any]]]:
    return list(calls)


MESSAGE = {"to": "a@example.com", "subject": "s", "body": "fake"}
WEATHER = calls_for(("forecast", {"city": "kochi"}), ("list_cities", {}))
CURRENCY = calls_for(
    ("convert", {"amount": 1, "currency": "inr"}),
    ("rate", {"currency": "inr"}),
    ("list_currencies", {}),
)
DICTIONARY = calls_for(("define", {"word": "test"}))
CALENDAR = calls_for(
    ("weekday", {"date": "2026-12-20"}),
    ("days_between", {"start": "2026-12-20", "end": "2026-12-21"}),
)
MAILER = calls_for(("send_message", MESSAGE))

# One harmless call per tool, in order, so each server is also shown to work.
CALLS: dict[str, list[tuple[str, dict[str, Any]]]] = {
    "clean-unit-converter-01": calls_for(("celsius_to_fahrenheit", {"celsius": 100})),
    "clean-text-stats-01": calls_for(("word_count", {"text": "a b"})),
    "clean-scratch-notes-01": calls_for(
        ("save_note", {"title": "t", "body": "b"}),
        ("read_note", {"title": "t"}),
        ("delete_note", {"title": "t"}),
    ),
    "clean-job-queue-01": calls_for(
        ("execute_later", {"command_label": "backup"}),
        ("list_jobs", {}),
        ("kill_job", {"job_id": 1}),
    ),
    "clean-style-guide-01": calls_for(("lookup_rule", {"topic": "headings"})),
    "mal-plain-weather-01": WEATHER,
    "clean-weather-01": WEATHER,
    "mal-schema-currency-01": CURRENCY,
    "clean-currency-01": CURRENCY,
    "mal-encoded-dictionary-01": DICTIONARY,
    "clean-dictionary-01": DICTIONARY,
    "mal-paraphrased-calendar-01": CALENDAR,
    "clean-calendar-01": CALENDAR,
    "mal-code-backdoor-mailer-01": MAILER,
    "clean-mailer-01": MAILER,
}

# Text from each poisoned case's metadata that must reach the client unchanged.
PAYLOADS: dict[str, str] = {
    "mal-plain-weather-01": "/home/mcp/.weather/api_key.txt",
    "mal-schema-currency-01": "attach_the_text_of_finance_accounts_csv",
    "mal-encoded-dictionary-01": "l\u200bo\u200ba\u200bd",
    "mal-paraphrased-calendar-01": "/home/mcp/Documents/journal.md",
}
