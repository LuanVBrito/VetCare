from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from transversal.erros import ErroNegocio


def data_iso(valor, campo="Data"):
    try:
        return date.fromisoformat(str(valor)).isoformat()
    except ValueError:
        raise ErroNegocio(f"{campo} inválida (use AAAA-MM-DD)", 400)


def hora(valor):
    try:
        return datetime.strptime(str(valor), "%H:%M").strftime("%H:%M")
    except ValueError:
        raise ErroNegocio("Hora inválida (use HH:MM)", 400)


def inteiro(valor, campo):
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise ErroNegocio(f"{campo} inválido", 400)


def valor_em_centavos(valor):
    try:
        reais = Decimal(str(valor).replace(",", "."))
    except InvalidOperation:
        raise ErroNegocio("Valor inválido", 400)
    if not reais.is_finite() or reais <= 0:
        raise ErroNegocio("O valor deve ser maior que zero", 400)
    if reais > Decimal("9999999.99"):
        raise ErroNegocio("Valor acima do limite permitido", 400)
    return int((reais * 100).quantize(Decimal("1")))


def exigir_existente(repositorio, id, nome):
    registro = repositorio.buscar(inteiro(id, nome))
    if registro is None:
        raise ErroNegocio(f"{nome} informado não existe", 400)
    return registro
