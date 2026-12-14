from datetime import date

import pytest

from services.validation import DECLARATIONS, validate_donation, validate_request

TODAY = date(2026, 12, 14)
OK = {k: True for k in DECLARATIONS}


def check(**kw):
    args = dict(medicine_name="Paracetamol", strength="500 mg", dosage_form="Tablet", quantity=5,
                city="Hyderabad, India", expiry_month="2027-08", declarations=OK, today=TODAY)
    args.update(kw)
    return validate_donation(**args)


def test_valid_donation():
    assert check() == []


def test_strength_optional():
    assert check(strength="") == []


@pytest.mark.parametrize("name", ["", "  ", None])
def test_name_required(name):
    assert "Enter the medicine name." in check(medicine_name=name)


@pytest.mark.parametrize("qty", [0, -1, 10001, 2.5, "3", True])
def test_bad_quantity(qty):
    assert any("Quantity" in e for e in check(quantity=qty))


@pytest.mark.parametrize("exp", ["2027-13", "27-08", "2027/08", "", "Aug 2027"])
def test_bad_expiry_format(exp):
    assert "Enter the expiry month in YYYY-MM format." in check(expiry_month=exp)


def test_expired_item_rejected():
    assert any("past its expiry" in e for e in check(expiry_month="2026-11"))


def test_current_month_allowed():
    assert check(expiry_month="2026-12") == []


def test_far_future_rejected():
    assert any("too far ahead" in e for e in check(expiry_month="2060-01"))


@pytest.mark.parametrize("key", list(DECLARATIONS))
def test_each_declaration_required(key):
    decl = dict(OK, **{key: False})
    assert any(DECLARATIONS[key] in e for e in check(declarations=decl))


def test_bad_city_and_form():
    errors = check(city="Atlantis", dosage_form="Injection")
    assert "Choose a city from the list." in errors
    assert "Choose a valid form from the list." in errors


@pytest.mark.parametrize("name", ["Paracetamol call 98765 43210", "mail me a@b.com"])
def test_contact_details_rejected(name):
    assert any("contact details" in e for e in check(medicine_name=name))


def test_request_validation():
    assert validate_request("ORS", 10, "High", "") == []
    errs = validate_request("", 0, "Critical", "x" * 200)
    assert len(errs) == 4
