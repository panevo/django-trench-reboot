from django.core.checks import CheckMessage, Error, register

from pyotp import random_base32
from typing import Any, List

from trench.backends.base import get_validity_period
from trench.command.create_otp import create_otp_command
from trench.settings import HANDLER, trench_settings


@register()
def check_validity_periods(app_configs: Any, **kwargs: Any) -> List[CheckMessage]:
    """
    Report each method whose VALIDITY_PERIOD the installed pyotp refuses.

    pyotp 2.12 and newer refuse an interval above 120 seconds. Building a
    one-time password the same way the backends do finds this when the project
    starts, rather than when a user asks for a code or logs in.
    """
    errors: List[CheckMessage] = []
    for method_name, method_config in trench_settings.MFA_METHODS.items():
        if not method_config[HANDLER].USES_TOTP:
            continue
        validity_period = get_validity_period(method_config)
        try:
            create_otp_command(secret=random_base32(), interval=validity_period)
        except ValueError as cause:
            errors.append(
                Error(
                    f"The {method_name} MFA method's validity period of "
                    f"{validity_period} seconds is refused by pyotp: {cause}",
                    hint="Lower VALIDITY_PERIOD for the method, or "
                    "DEFAULT_VALIDITY_PERIOD if the method doesn't set one.",
                    id="trench.E001",
                )
            )
    return errors
