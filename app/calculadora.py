
from dataclasses import dataclass
from datetime import date, datetime
from typing import Callable
from zoneinfo import ZoneInfo

from app import menu

UMBRAL_DESCUENTO = 50_000
CAFE_DE_LA_CASA = "CAFE_CASA"
MARTES = 1

CUPON_VALIDO = "CAFE10"
DESCUENTO_CUPON = 10_000
MAX_UNIDADES_PRODUCTO = 10


class PedidoInvalido(Exception):
    pass


@dataclass(frozen=True)
class Item:
    codigo: str
    cantidad: int


@dataclass(frozen=True)
class Resumen:
    subtotal: int
    descuento: int
    total: int


def hoy_en_bogota() -> date:
    return datetime.now(ZoneInfo("America/Bogota")).date()


class CalculadoraPedido:

    def __init__(self, hoy: Callable[[], date] = hoy_en_bogota):
        self.hoy = hoy

    def calcular(
        self,
        items: list[Item],
        cupon: str | None = None
    ) -> Resumen:

        # R2: Validacion del pedido
        if not items:
            raise PedidoInvalido("El pedido no tiene productos")

        subtotal = 0
        cantidades: dict[str, int] = {}

        for item in items:

            if item.cantidad < 1:
                raise PedidoInvalido(
                    f"Cantidad inválida para {item.codigo}"
                )

            producto = menu.buscar(item.codigo)

            if producto is None:
                raise PedidoInvalido(
                    f"No existe el producto {item.codigo}"
                )

            # R6: Maximo 10 unidades por producto
            cantidades[producto.codigo] = (
                cantidades.get(producto.codigo, 0)
                + item.cantidad
            )

            if cantidades[producto.codigo] > MAX_UNIDADES_PRODUCTO:
                raise PedidoInvalido(
                    f"Máximo 10 unidades de {producto.codigo}"
                )

            # R1 y R4: Calculo del subtotal
            subtotal += (
                self._precio_del_dia(producto) * item.cantidad
            )

        # R3: Descuento del 10%
        descuento = (
            subtotal // 10
            if subtotal >= UMBRAL_DESCUENTO
            else 0
        )

        # R5: Cupon de descuento
        if cupon is not None:

            if cupon != CUPON_VALIDO:
                raise PedidoInvalido("Cupón inválido")

            saldo = subtotal - descuento

            descuento += min(DESCUENTO_CUPON, saldo)

        total = subtotal - descuento

        return Resumen(subtotal, descuento, total)

    def _precio_del_dia(self, producto: menu.Producto) -> int:

        # R4: Promocion de los martes
        if (
            self.hoy().weekday() == MARTES
            and producto.codigo == CAFE_DE_LA_CASA
        ):
            return producto.precio // 2

        return producto.precio
