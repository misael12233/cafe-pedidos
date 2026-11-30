# Cafe La Montana - API de pedidos

API REST para la gestion y calculo de pedidos de una
cafeteria, desarrollada con Python y FastAPI.

## Objetivo del proyecto

Implementar nuevas reglas de negocio mediante pruebas
automatizadas, control de versiones, integracion continua
y despliegue continuo.

## Tecnologias utilizadas

- Python.
- FastAPI.
- Pytest.
- Git y GitHub.
- GitHub Actions.
- Docker.
- Render.

## Historias de usuario

| Regla | Descripcion | Estado |
|---|---|---|
| R1 | Calculo del subtotal | Implementada |
| R2 | Validacion de pedidos | Implementada |
| R3 | Descuento del 10% | Implementada |
| R4 | Cafe a mitad de precio los martes | Verificada |
| R5 | Cupon CAFE10 | Implementada |
| R6 | Maximo 10 unidades por producto | Implementada |

## Resultados de las pruebas

| Etapa | Pruebas exitosas |
|---|---:|
| Proyecto inicial | 8 |
| HU-R4 | 15 |
| HU-R5 | 20 |
| HU-R6 | 26 |
| Integracion QA/PO | 34 |

Resultados finales:

- 24 pruebas unitarias.
- 10 pruebas de integracion.
- 34 pruebas automatizadas exitosas.
- 8 verificaciones exitosas en produccion.

## Metodologia de desarrollo

Se aplico TDD en las historias R5 y R6, registrando
primero las pruebas fallidas y posteriormente la
implementacion de las funcionalidades.

R4 estaba implementada en el proyecto suministrado,
por lo que se agregaron pruebas de verificacion.

Los cambios fueron incorporados mediante ramas
independientes y Pull Requests con pruebas obligatorias.

## Integracion y despliegue continuo

GitHub Actions ejecuta las pruebas automatizadas.
Los cambios integrados en main activan el despliegue
en Render mediante un Deploy Hook.

La rama main esta protegida y exige pruebas exitosas
antes de integrar los cambios.

## Instalacion local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

## Ejecutar las pruebas

```powershell
python -m pytest -v
```

## Ejecutar la API

```powershell
python -m uvicorn app.main:app --reload
```

Documentacion local:

http://127.0.0.1:8000/docs

## API en produccion

https://cafe-pedidos-eflh.onrender.com/docs

## Endpoints

| Metodo | Ruta |
|---|---|
| GET | /api/menu |
| POST | /api/pedidos/total |
| GET | /health |
| GET | /info |

## Organizacion del sprint

Modalidad de desarrollo: individual.

Responsabilidades asumidas:

- Integrador DevOps.
- Desarrollador HU-R4.
- Desarrollador HU-R5.
- Desarrollador HU-R6.
- Calidad y producto QA/PO.

## Adaptaciones y limitaciones

Debido al desarrollo individual, no se realizaron
revisiones independientes entre integrantes.

Las historias se integraron secuencialmente y no
se presentaron conflictos de merge.

Las pruebas de integracion se incorporaron despues
de integrar las tres historias.

La adaptacion de la actividad grupal queda sujeta
a la aprobacion del docente.

## Version objetivo

v1.1.0

## Autor

Misael Segundo Iguaran Epieyu

Proyecto academico de desarrollo de software.
