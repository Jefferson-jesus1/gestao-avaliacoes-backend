from functools import wraps
from flask import g
from flask_jwt_extended import verify_jwt_in_request
from app.utils.api import require


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        require(g.usuario.tipo == 'admin', 'Acesso permitido apenas para administradores.', 403)
        return fn(*args, **kwargs)
    return wrapper
