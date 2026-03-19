from __future__ import annotations

import bcrypt
import re


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(ValueError):
    pass


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def validate_email(email: str) -> str:
    normalized = email.strip().lower()
    if not normalized or not EMAIL_RE.match(normalized):
        raise ValidationError("Informe um e-mail válido.")
    return normalized


def validate_required(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValidationError(f"O campo '{field_name}' é obrigatório.")
    return normalized


def validate_password_strength(password: str, minimum_length: int) -> str:
    if len(password) < minimum_length:
        raise ValidationError(
            f"A password deve ter pelo menos {minimum_length} caracteres."
        )
    return password
