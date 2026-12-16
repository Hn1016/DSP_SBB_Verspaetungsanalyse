from sbb_delays import bericht


def test_check_pages_within_limits():
    assert bericht.check_pages(1, 5) == []


def test_check_pages_one_pager_too_long():
    assert bericht.check_pages(2, 5) == ["One-Pager hat 2 Seiten, erlaubt 1"]


def test_check_pages_report_too_long():
    assert bericht.check_pages(1, 6) == ["Bericht hat 6 Seiten, erlaubt 5"]


def test_heading_is_first_level_one_heading():
    assert bericht.heading("Text\n## Unter\n# Teil 2: Antwort\n# Zweite") == "Teil 2: Antwort"
