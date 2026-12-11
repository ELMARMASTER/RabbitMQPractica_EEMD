# Práctica RabbitMQ con FastAPI

API CRUD de usuarios con **FastAPI** y **PostgreSQL** que publica un mensaje en **RabbitMQ** con cada operación. Un consumidor aparte lee la cola y guarda los mensajes en un archivo de texto.

## Partes

- `send.py`: API FastAPI (productor). Guarda usuarios con SQLAlchemy y publica eventos en la cola `unachlidts` con `aio-pika`.
- `receive.py`: consumidor con `pika` que escribe cada mensaje en `mensajes_recibidos.txt`.
- `docker-compose.yml`: levanta RabbitMQ (con panel de administración) y PostgreSQL.

## Cómo correrlo

```bash
docker compose up -d
pip install -r requirements.txt
uvicorn send:app --reload      # API en http://localhost:8000/docs
python receive.py              # en otra terminal
```

Panel de RabbitMQ: http://localhost:15672

> Las credenciales del `docker-compose.yml` son solo para desarrollo local.
