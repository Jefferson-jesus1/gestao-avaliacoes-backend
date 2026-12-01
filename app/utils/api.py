"""Validação de contratos JSON e falhas de negócio."""
from datetime import date
from decimal import Decimal, InvalidOperation
import re
from flask import request


class ApiError(Exception):
    def __init__(self, message, status=400):
        self.message, self.status = message, status


def require(condition, message, status=400):
    if not condition:
        raise ApiError(message, status)


def body():
    require(request.is_json, 'O corpo deve ser JSON.', 415)
    data = request.get_json()  # BadRequest tratado globalmente
    require(isinstance(data, dict), 'O corpo deve ser um objeto JSON.')
    return data


def fields(data, allowed):
    require(not (set(data) - set(allowed)), 'Campos desconhecidos ou não permitidos: ' + ', '.join(sorted(set(data) - set(allowed))))


def text(value, name, maximum=150):
    require(isinstance(value, str) and bool(value.strip()) and len(value) <= maximum,
            f'{name}: texto obrigatório, máximo {maximum} caracteres.')
    return value.strip()


def integer(value, name, minimum=1, maximum=4294967295):
    require(type(value) is int and minimum <= value <= maximum,
            f'{name}: inteiro entre {minimum} e {maximum}.')
    return value


def enum(value, name, choices):
    require(isinstance(value, str) and value in choices, f'{name}: valores permitidos: {", ".join(choices)}.')
    return value


def money(value, name):
    require(type(value) in (str, int, float, Decimal), f'{name}: decimal obrigatório.')
    try:
        result = Decimal(str(value))
        require(result.is_finite() and 0 < result <= Decimal('999.99') and result == result.quantize(Decimal('.01')),
                f'{name}: positivo, até 999.99 e no máximo duas casas decimais.')
        return result.quantize(Decimal('.01'))
    except (InvalidOperation, ValueError):
        raise ApiError(f'{name}: decimal inválido.')


def iso_date(value, name):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), f'{name}: use YYYY-MM-DD.')
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ApiError(f'{name}: data inválida.')


def query_int(name, default=None, minimum=1, maximum=4294967295):
    value = request.args.get(name)
    if value is None:
        return default
    require(len(value) <= 10 and bool(re.fullmatch(r'[0-9]+', value)), f'{name}: inteiro inválido.')
    return integer(int(value), name, minimum, maximum)
