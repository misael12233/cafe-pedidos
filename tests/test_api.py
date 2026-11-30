
from datetime import date

from fastapi.testclient import TestClient

from app.main import app, calculadora

cliente = TestClient(app)


# Pruebas originales

def test_calcula_el_total_de_un_pedido():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 2},
        {"codigo": "PANDEBONO", "cantidad": 1},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json()["total"] == 9500


def test_pedido_vacio_responde_400():
    respuesta = cliente.post("/api/pedidos/total", json=[])

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "detail": "El pedido no tiene productos"
    }


# HU-R4: Promocion de los martes

def test_api_r4_promocion_martes(monkeypatch):
    monkeypatch.setattr(
        calculadora, "hoy", lambda: date(2026, 11, 3)
    )

    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "CAFE_CASA", "cantidad": 1}
    ])

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "subtotal": 16000,
        "descuento": 0,
        "total": 16000
    }


def test_api_r4_precio_normal_lunes(monkeypatch):
    monkeypatch.setattr(
        calculadora, "hoy", lambda: date(2026, 11, 2)
    )

    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "CAFE_CASA", "cantidad": 1}
    ])

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "subtotal": 32000,
        "descuento": 0,
        "total": 32000
    }


# HU-R5: Cupon CAFE10

def test_api_r5_cupon_valido(monkeypatch):
    monkeypatch.setattr(
        calculadora, "hoy", lambda: date(2026, 11, 2)
    )

    respuesta = cliente.post(
        "/api/pedidos/total?cupon=CAFE10",
        json=[
            {"codigo": "CAFE_CASA", "cantidad": 1},
            {"codigo": "CAPUCHINO", "cantidad": 2},
            {"codigo": "TINTO", "cantidad": 1},
        ]
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "subtotal": 50000,
        "descuento": 15000,
        "total": 35000
    }


def test_api_r5_total_no_negativo():
    respuesta = cliente.post(
        "/api/pedidos/total?cupon=CAFE10",
        json=[
            {"codigo": "TINTO", "cantidad": 2},
            {"codigo": "PANDEBONO", "cantidad": 1},
        ]
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "subtotal": 9500,
        "descuento": 9500,
        "total": 0
    }


def test_api_r5_cupon_invalido():
    respuesta = cliente.post(
        "/api/pedidos/total?cupon=ABC",
        json=[
            {"codigo": "TINTO", "cantidad": 2}
        ]
    )

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "detail": "Cupón inválido"
    }


# HU-R6: Limite de unidades

def test_api_r6_diez_unidades_permitidas():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 10}
    ])

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "subtotal": 30000,
        "descuento": 0,
        "total": 30000
    }


def test_api_r6_once_unidades_rechazadas():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 11}
    ])

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "detail": "Máximo 10 unidades de TINTO"
    }


def test_api_r6_productos_repetidos():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 6},
        {"codigo": "TINTO", "cantidad": 5},
    ])

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "detail": "Máximo 10 unidades de TINTO"
    }
