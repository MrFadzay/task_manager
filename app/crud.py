import uuid
from typing import List, Dict, Optional
from .models import Task, CreateTaskSchema, UpdateTaskSchema

# Временное хранилище в памяти, имитирующее базу данных
db: Dict[uuid.UUID, Task] = {}


def clear_db():
    """Очищает хранилище данных."""
    db.clear()


def create_task(task_data: CreateTaskSchema) -> Task:
    """
    Создает новую задачу и сохраняет ее в 'базе данных'.

    Args:
        task_data: Данные для создания задачи.

    Returns:
        Созданный объект задачи.
    """
    new_task = Task(**task_data.model_dump())
    db[new_task.id] = new_task
    return new_task


def get_all_tasks() -> List[Task]:
    """
    Возвращает список всех задач из 'базы данных'.

    Returns:
        Список всех задач.
    """
    return list(db.values())


def get_task_by_id(task_id: uuid.UUID) -> Optional[Task]:
    """
    Находит задачу по ее ID.

    Args:
        task_id: Уникальный идентификатор задачи.

    Returns:
        Объект задачи, если найден, иначе None.
    """
    return db.get(task_id)


def update_task_by_id(task_id: uuid.UUID, task_data: UpdateTaskSchema) -> Optional[Task]:
    """
    Обновляет задачу по ее ID, используя частичные данные.
    Обновляются только те поля, которые были переданы в task_data.

    Args:
        task_id: Уникальный идентификатор задачи для обновления.
        task_data: Данные для обновления.

    Returns:
        Обновленный объект задачи, если найден, иначе None.
    """
    task = db.get(task_id)
    if not task:
        return None

    update_data = task_data.model_dump(exclude_unset=True)

    if not update_data:
        return task

    # Pydantic v2: model_copy() для создания копии с обновленными полями
    updated_task = task.model_copy(update=update_data)
    db[task_id] = updated_task
    return updated_task


def delete_task_by_id(task_id: uuid.UUID) -> Optional[Task]:
    """
    Удаляет задачу по ее ID.

    Args:
        task_id: Уникальный идентификатор задачи для удаления.

    Returns:
        Удаленный объект задачи, если он был найден, иначе None.
    """
    return db.pop(task_id, None)
