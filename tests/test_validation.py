import pytest

from services.validation import validate_demo_inquiry

VALID = ("Fictional sample X", "Sample Community Program A", "1–5 (demo)",
         "2030-06", "Fictional unopened example", True)


def check(**overrides):
    names = ["sample_label", "program_name", "quantity_band", "expiry_month",
             "packaging_note", "fictional_acknowledged"]
    args = dict(zip(names, VALID))
    args.update(overrides)
    return validate_demo_inquiry(**args)


def test_valid_inquiry_has_no_errors():
    assert check() == []


@pytest.mark.parametrize("label", ["", "   ", None])
def test_missing_label_is_rejected(label):
    assert "Enter a fictional sample label." in check(sample_label=label)


def test_acknowledgement_is_required():
    assert "Confirm that all entered information is fictional." in check(fictional_acknowledged=False)


@pytest.mark.parametrize("expiry", ["2030-13", "2030-00", "30-06", "2030/06", "", "June 2030", "2030-6"])
def test_bad_expiry_rejected(expiry):
    assert "Enter the expiry month in YYYY-MM format." in check(expiry_month=expiry)


def test_expiry_whitespace_is_trimmed():
    assert check(expiry_month=" 2030-06 ") == []


def test_bad_quantity_and_packaging_rejected():
    errors = check(quantity_band="500", packaging_note="anything")
    assert "Choose a valid demo quantity band." in errors
    assert "Choose a valid demo packaging description." in errors


def test_unknown_program_rejected_when_list_given():
    errors = check(program_name="Real Pharmacy", valid_program_names={"Sample Community Program A"})
    assert "That program is not available. Please choose from the list." in errors


@pytest.mark.parametrize("label", ["call me jo@example.com", "555 123 4567", "+1 (555) 123-4567"])
def test_personal_looking_labels_rejected(label):
    assert any("contact details" in e for e in check(sample_label=label))


def test_overlong_label_rejected():
    assert any("under 60" in e for e in check(sample_label="x" * 61))
