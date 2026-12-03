"""
Shared form validation helpers for the Hospital Management System.
Ensures consistent validation for phone numbers, dates, age/DOB, and numeric amounts.
"""

import re
from datetime import date, datetime


PHONE_REGEX = re.compile(r"^[6-9]\d{9}$")
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_phone(phone, label="Phone number"):
    """Validate an Indian 10-digit mobile number starting with 6-9."""
    cleaned = (phone or "").strip()
    if not PHONE_REGEX.match(cleaned):
        return None, f"{label} must be a valid 10-digit Indian mobile number (starting with 6-9)."
    return cleaned, None


def validate_email(email, required=False):
    """Validate email format when provided or required."""
    cleaned = (email or "").strip()
    if not cleaned:
        if required:
            return None, "Email address is required."
        return None, None
    if not EMAIL_REGEX.match(cleaned):
        return None, "Please enter a valid email address."
    return cleaned, None


def parse_date(value, label="Date", required=True):
    """Parse YYYY-MM-DD date strings safely."""
    cleaned = (value or "").strip()
    if not cleaned:
        if required:
            return None, f"{label} is required."
        return None, None
    try:
        parsed = datetime.strptime(cleaned, "%Y-%m-%d").date()
        return parsed, None
    except ValueError:
        return None, f"{label} must be in YYYY-MM-DD format."


def validate_dob(dob_str):
    """Validate date of birth (cannot be in future; age must be 0-120 years)."""
    dob, err = parse_date(dob_str, label="Date of birth", required=True)
    if err:
        return None, err
    today = date.today()
    if dob > today:
        return None, "Date of birth cannot be in the future."
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    if age < 0 or age > 120:
        return None, "Calculated patient age must be between 0 and 120 years."
    return dob, None


def parse_non_negative_float(value, label="Amount", allow_zero=True):
    """Parse a decimal value and enforce >= 0 (or > 0)."""
    try:
        num = round(float(value), 2)
    except (TypeError, ValueError):
        return None, f"{label} must be a valid number."
    if allow_zero and num < 0:
        return None, f"{label} cannot be negative."
    if not allow_zero and num <= 0:
        return None, f"{label} must be greater than zero."
    return num, None


def parse_non_negative_int(value, label="Quantity", allow_zero=True):
    """Parse an integer value and enforce >= 0 (or > 0)."""
    try:
        num = int(value)
    except (TypeError, ValueError):
        return None, f"{label} must be a whole number."
    if allow_zero and num < 0:
        return None, f"{label} cannot be negative."
    if not allow_zero and num <= 0:
        return None, f"{label} must be greater than zero."
    return num, None
