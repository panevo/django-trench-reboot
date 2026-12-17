import pytest

from pyotp import TOTP, random_base32

from trench.checks import check_validity_periods
from trench.settings import trench_settings


def _pyotp_refuses_interval(interval: int) -> bool:
    try:
        TOTP(random_base32(), interval=interval)
    except ValueError:
        return True
    return False


def test_check_passes_on_the_test_project_settings():
    assert check_validity_periods(app_configs=None) == []


@pytest.mark.skipif(
    not _pyotp_refuses_interval(600),
    reason="the installed pyotp accepts intervals above 120 seconds",
)
def test_check_reports_a_validity_period_pyotp_refuses(monkeypatch):
    monkeypatch.setitem(trench_settings.MFA_METHODS["email"], "VALIDITY_PERIOD", 600)

    errors = check_validity_periods(app_configs=None)

    assert [error.id for error in errors] == ["trench.E001"]
    assert "email" in errors[0].msg
    assert "600" in errors[0].msg


def test_check_skips_backends_whose_codes_are_not_totp(monkeypatch):
    monkeypatch.setitem(
        trench_settings.MFA_METHODS["secure_email"], "VALIDITY_PERIOD", 600
    )
    monkeypatch.setitem(trench_settings.MFA_METHODS["yubi"], "VALIDITY_PERIOD", 600)

    assert check_validity_periods(app_configs=None) == []
