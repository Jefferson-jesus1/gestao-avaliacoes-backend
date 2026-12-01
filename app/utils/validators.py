import re


EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def validate_email(email: str) -> bool:
    return bool(email and len(email) <= 255 and EMAIL_RE.match(email))


def validate_password(password: str) -> tuple[bool, str | None]:
    # O enunciado não define política de complexidade. Portanto, a API apenas
    # exige uma senha não vazia e deixa a proteção a cargo do hash seguro.
    if not isinstance(password, str) or len(password) == 0:
        return False, "A senha não pode ser vazia."
    return True, None
