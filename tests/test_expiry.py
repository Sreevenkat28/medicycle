from datetime import date

from services import expiry

TODAY = date(2026, 12, 14)


def test_month_end_and_days_left():
    assert expiry.parse_month_end("2027-02") == date(2027, 2, 28)
    assert expiry.parse_month_end("2028-02") == date(2028, 2, 29)
    assert expiry.days_left("2026-12", TODAY) == 17


def test_current_month_is_not_expired_previous_is():
    assert not expiry.is_expired("2026-12", TODAY)
    assert expiry.is_expired("2026-11", TODAY)


def test_bands():
    assert expiry.band("2026-11", TODAY) == expiry.BAND_EXPIRED
    assert expiry.band("2026-12", TODAY) == expiry.BAND_30
    assert expiry.band("2027-02", TODAY) == expiry.BAND_90
    assert expiry.band("2027-05", TODAY) == expiry.BAND_180
    assert expiry.band("2028-01", TODAY) == expiry.BAND_LATER


def test_add_months_and_min_rule():
    assert expiry.add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert expiry.add_months(date(2026, 12, 14), 3) == date(2027, 3, 14)
    assert expiry.meets_min_months("2027-03", 3, TODAY)
    assert not expiry.meets_min_months("2027-02", 3, TODAY)
    assert expiry.meets_min_months("2026-12", 0, TODAY)


def test_months_from_now_and_describe():
    assert expiry.months_from_now(2, TODAY) == "2027-02"
    assert "days left" in expiry.describe("2027-02", TODAY)
    assert "expired" in expiry.describe("2026-10", TODAY)
