# FastAPI services: todo and shorturl

Два микросервиса на FastAPI с хранением данных в SQLite.

## Структура

- `todo_app/` — CRUD для задач
- `shorturl_app/` — сокращатель ссылок

## Локальный запуск

todo:
    cd todo_app
    pip install -r requirements.txt
    mkdir -p data
    DATA_DIR=./data uvicorn main:app --reload --port 8000

shorturl:
    cd shorturl_app
    pip install -r requirements.txt
    mkdir -p data
    DATA_DIR=./data uvicorn main:app --reload --port 8001

Документация: http://localhost:8000/docs и http://localhost:8001/docs

## Docker

    docker volume create todo_data
    docker volume create shorturl_data

    docker build -t aleksey929292/todo-service:latest todo_app/
    docker build -t aleksey929292/shorturl-service:latest shorturl_app/

    docker run -d -p 8000:80 -v todo_data:/app/data aleksey929292/todo-service:latest
    docker run -d -p 8001:80 -v shorturl_data:/app/data aleksey929292/shorturl-service:latest

## Docker Hub

- https://hub.docker.com/r/aleksey929292/todo-service
- https://hub.docker.com/r/aleksey929292/shorturl-service