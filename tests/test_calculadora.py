from datetime import date

import pytest

from app.calculadora import CalculadoraPedido, Item, PedidoInvalido

# Día fijo: lunes 2 de noviembre de 2026.
# Así la prueba da el mismo resultado cualquier día que se ejecute.
LUNES = date(2026, 11, 2)
calculadora = CalculadoraPedido(hoy=lambda: LUNES)


def test_suma_precio_por_cantidad():  # R1
    r = calculadora.calcular([Item("TINTO", 2), Item("PANDEBONO", 1)])

    assert r.subtotal == 9_500
    assert r.descuento == 0
    assert r.total == 9_500


def test_pedido_vacio_es_invalido():  # R2
    with pytest.raises(PedidoInvalido, match="no tiene productos"):
        calculadora.calcular([])


def test_cantidad_cero_es_invalida():  # R2
    with pytest.raises(PedidoInvalido):
        calculadora.calcular([Item("TINTO", 0)])


def test_producto_inexistente_es_invalido():
    with pytest.raises(PedidoInvalido, match="TE_VERDE"):
        calculadora.calcular([Item("TE_VERDE", 1)])


def test_justo_en_el_umbral_hay_descuento():  # R3: 50.000 exactos
    r = calculadora.calcular([
        Item("CAFE_CASA", 1),   # 32.000
        Item("CAPUCHINO", 2),   # 15.000
        Item("TINTO", 1),       #  3.000
    ])

    assert r.subtotal == 50_000
    assert r.descuento == 5_000
    assert r.total == 45_000


def test_poco_antes_del_umbral_no_hay_descuento():  # R3: 49.500
    r = calculadora.calcular([
        Item("CAFE_CASA", 1),   # 32.000
        Item("PANDEBONO", 5),   # 17.500
    ])

    assert r.subtotal == 49_500
    assert r.descuento == 0


# HU-R4: Promocion del cafe de la casa los martes

MARTES = date(2026, 11, 3)


def test_r4_cafe_casa_mitad_de_precio_el_martes():
    calculadora_martes = CalculadoraPedido(hoy=lambda: MARTES)

    r = calculadora_martes.calcular([
        Item("CAFE_CASA", 1)
    ])

    assert r.subtotal == 16_000
    assert r.descuento == 0
    assert r.total == 16_000


def test_r4_cafe_casa_precio_normal_el_lunes():
    r = calculadora.calcular([
        Item("CAFE_CASA", 1)
    ])

    assert r.subtotal == 32_000
    assert r.descuento == 0
    assert r.total == 32_000


@pytest.mark.parametrize("codigo,cantidad,esperado", [
    ("TINTO", 2, 6_000),
    ("CAPUCHINO", 2, 15_000),
    ("PANDEBONO", 2, 7_000),
])
def test_r4_otros_productos_no_cambian(
    codigo, cantidad, esperado
):
    calculadora_martes = CalculadoraPedido(hoy=lambda: MARTES)

    r = calculadora_martes.calcular([
        Item(codigo, cantidad)
    ])

    assert r.subtotal == esperado
    assert r.descuento == 0
    assert r.total == esperado


def test_r4_descuento_r3_sobre_subtotal_rebajado():
    calculadora_martes = CalculadoraPedido(hoy=lambda: MARTES)

    r = calculadora_martes.calcular([
        Item("CAFE_CASA", 2),
        Item("CAPUCHINO", 2),
        Item("TINTO", 1),
    ])

    assert r.subtotal == 50_000
    assert r.descuento == 5_000
    assert r.total == 45_000


def test_r4_subtotal_rebajado_no_alcanza_umbral():
    calculadora_martes = CalculadoraPedido(hoy=lambda: MARTES)

    r = calculadora_martes.calcular([
        Item("CAFE_CASA", 3)
    ])

    assert r.subtotal == 48_000
    assert r.descuento == 0
    assert r.total == 48_000


# HU-R5: Cupon de descuento CAFE10

def test_r5_cupon_despues_del_descuento_r3():
    r = calculadora.calcular([
        Item("CAFE_CASA", 1),
        Item("CAPUCHINO", 2),
        Item("TINTO", 1),
    ], cupon="CAFE10")

    assert r.subtotal == 50_000
    assert r.descuento == 15_000
    assert r.total == 35_000


def test_r5_total_nunca_negativo():
    r = calculadora.calcular([
        Item("TINTO", 2),
        Item("PANDEBONO", 1),
    ], cupon="CAFE10")

    assert r.subtotal == 9_500
    assert r.descuento == 9_500
    assert r.total == 0


def test_r5_cupon_invalido():
    with pytest.raises(
        PedidoInvalido, match="Cupón inválido"
    ):
        calculadora.calcular([
            Item("TINTO", 2)
        ], cupon="ABC")


def test_r5_sin_cupon():
    r = calculadora.calcular([
        Item("CAFE_CASA", 1),
        Item("CAPUCHINO", 2),
        Item("TINTO", 1),
    ], cupon=None)

    assert r.subtotal == 50_000
    assert r.descuento == 5_000
    assert r.total == 45_000


def test_r5_pedido_igual_al_valor_del_cupon():
    r = calculadora.calcular([
        Item("TINTO", 1),
        Item("PANDEBONO", 2),
    ], cupon="CAFE10")

    assert r.subtotal == 10_000
    assert r.descuento == 10_000
    assert r.total == 0


# HU-R6: Maximo 10 unidades por producto

def test_r6_diez_unidades_permitidas():
    r = calculadora.calcular([
        Item("TINTO", 10)
    ])

    assert r.subtotal == 30_000
    assert r.descuento == 0
    assert r.total == 30_000


def test_r6_once_unidades_no_permitidas():
    with pytest.raises(
        PedidoInvalido, match="Máximo 10 unidades de TINTO"
    ):
        calculadora.calcular([
            Item("TINTO", 11)
        ])


def test_r6_productos_repetidos_superan_limite():
    with pytest.raises(
        PedidoInvalido, match="Máximo 10 unidades de TINTO"
    ):
        calculadora.calcular([
            Item("TINTO", 6),
            Item("TINTO", 5),
        ])


def test_r6_productos_repetidos_dentro_del_limite():
    r = calculadora.calcular([
        Item("TINTO", 6),
        Item("TINTO", 4),
    ])

    assert r.subtotal == 30_000
    assert r.total == 30_000


def test_r6_limite_independiente_por_producto():
    r = calculadora.calcular([
        Item("TINTO", 10),
        Item("PANDEBONO", 10),
    ])

    assert r.subtotal == 65_000
    assert r.descuento == 6_500
    assert r.total == 58_500


def test_r6_identifica_producto_que_supera_limite():
    with pytest.raises(
        PedidoInvalido, match="Máximo 10 unidades de CAPUCHINO"
    ):
        calculadora.calcular([
            Item("CAPUCHINO", 6),
            Item("TINTO", 2),
            Item("CAPUCHINO", 5),
        ])
