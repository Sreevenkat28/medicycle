from services.programs import SAMPLE_PROGRAMS, search_programs, service_areas


def test_all_entries_are_labelled_fictional():
    assert all("FICTIONAL SAMPLE" in p["review"] for p in SAMPLE_PROGRAMS)


def test_search_matches_name():
    assert [p["name"] for p in search_programs("program a")] == ["Sample Community Program A"]


def test_search_no_match_is_empty():
    assert search_programs("zzz-no-match") == []


def test_area_filter():
    assert len(search_programs("", "Sample Service Area North")) == 1
    assert len(service_areas()) == 2
