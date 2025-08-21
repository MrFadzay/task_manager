import uuid
from typing import List
from fastapi import FastAPI, HTTPException, status, Response, APIRouter
from . import crud
from .models import Task, CreateTaskSchema, UpdateTaskSchema

# --- Основное приложение ---
app = FastAPI(
    title="Task Manager API",
    description="Простое API для управления задачами в рамках тестового задания.",
    version="1.0.0",
)

# --- Роутер для основных эндпоинтов ---
api_router = APIRouter()


@api_router.post(
    "/tasks",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
    summary="Создать новую задачу",
    description="Создает новую задачу с указанным названием и описанием. "
                "Статус по умолчанию 'created'.",
)
def create_task_endpoint(task_data: CreateTaskSchema):
    return crud.create_task(task_data)


@api_router.get(
    "/tasks",
    response_model=List[Task],
    tags=["Tasks"],
    summary="Получить список всех задач",
)
def get_task_list_endpoint():
    """Возвращает список всех существующих задач."""
    return crud.get_all_tasks()


@api_router.get(
    "/tasks/{task_id}",
    response_model=Task,
    tags=["Tasks"],
    summary="Получить задачу по ID",
    responses={404: {"description": "Задача не найдена"}},
)
def get_task_endpoint(task_id: uuid.UUID):
    """Получает одну задачу по ее уникальному идентификатору."""
    task = crud.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return task


@api_router.put(
    "/tasks/{task_id}",
    response_model=Task,
    tags=["Tasks"],
    summary="Обновить задачу по ID",
    description="Обновляет одно или несколько полей задачи: название, описание или статус.",
    responses={404: {"description": "Задача не найдена"}},
)
def update_task_endpoint(task_id: uuid.UUID, task_data: UpdateTaskSchema):
    """Обновляет задачу по ее ID. Если задача не найдена, возвращает 404."""
    updated_task = crud.update_task_by_id(task_id, task_data)
    if updated_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return updated_task


@api_router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tasks"],
    summary="Удалить задачу по ID",
    responses={404: {"description": "Задача не найдена"}},
)
def delete_task_endpoint(task_id: uuid.UUID):
    """
    Удаляет задачу по ее ID.
    Возвращает 204 No Content в случае успеха.
    Возвращает 404 Not Found, если задача не существует.
    """
    deleted_task = crud.delete_task_by_id(task_id)
    if deleted_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Роутер для служебных/тестовых эндпоинтов ---
# В реальном проекте такое использовать не буду
testing_router = APIRouter()


@testing_router.post(
    "/testing/clear-db",
    tags=["Testing"],
    summary="Очистить базу данных",
    description="Удаляет все задачи из хранилища. Используется для тестов.",
    status_code=status.HTTP_204_NO_CONTENT,
)
def clear_db_endpoint():
    crud.clear_db()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Подключение роутеров к приложению ---
app.include_router(api_router)
app.include_router(testing_router)


@app.get("/", tags=["Root"], summary="Корневой эндпоинт")
def read_root():
    """Простой эндпоинт для проверки, что API работает."""
    return {"message": "Welcome to Task Manager API!"}
