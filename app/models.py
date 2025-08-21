from datetime import datetime
import uuid
from enum import Enum
from typing import Optional, Dict, List, Annotated
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    ValidationInfo
)


class TaskStatus(str, Enum):
    """Перечисление возможных статусов задачи.

    Attributes:
        CREATED: Начальный статус задачи при создании
        IN_PROGRESS: Задача находится в процессе выполнения
        COMPLETED: Задача завершена
    """
    CREATED = "created"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

    def can_transition_to(self, new_status: 'TaskStatus') -> bool:
        """Проверяет, возможен ли переход в новый статус.

        Args:
            new_status: Статус, в который осуществляется переход

        Returns:
            bool: True если переход возможен, False если нет
        """
        transitions: Dict[TaskStatus, List[TaskStatus]] = {
            TaskStatus.CREATED: [TaskStatus.IN_PROGRESS],
            TaskStatus.IN_PROGRESS: [TaskStatus.COMPLETED],
            TaskStatus.COMPLETED: []
        }
        return new_status in transitions.get(self, [])


class TaskBase(BaseModel):
    """Базовая схема для задачи, содержащая общие поля.

    Attributes:
        title: Название задачи, не может быть пустым
        description: Подробное описание задачи
        created_at: Дата и время создания задачи
    """
    title: Annotated[str, Field(min_length=1, max_length=100)] = Field(
        description="Название задачи"
    )
    description: Annotated[str, Field(max_length=1000)] = Field(
        description="Подробное описание задачи"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Дата и время создания задачи"
    )

    @field_validator('title')
    def title_cannot_be_empty(cls, v: str) -> str:
        """Проверка на пустое название задачи."""
        if not v.strip():
            raise ValueError("Название задачи не может быть пустым")
        return v.strip()


class CreateTaskSchema(TaskBase):
    """Схема для создания новой задачи.

    Наследует все поля от TaskBase и добавляет валидацию.
    """
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "title": "Подготовить презентацию",
            "description": "Подготовить презентацию для встречи с клиентом"
        }
    })


class UpdateTaskSchema(BaseModel):
    """Схема для обновления существующей задачи.

    Все поля опциональны для частичного обновления данных.
    При обновлении статуса проверяется возможность перехода.
    """
    title: Optional[Annotated[str, Field(min_length=1, max_length=100)]] = None
    description: Optional[Annotated[str, Field(max_length=1000)]] = None
    status: Optional[TaskStatus] = None

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "title": "Обновить презентацию",
            "description": "Добавить новые слайды по функционалу",
            "status": "in_progress"
        }
    })

    @field_validator('status')
    def validate_status_transition(
        cls,
        v: Optional[TaskStatus],
        info: ValidationInfo
    ) -> Optional[TaskStatus]:
        """Проверка возможности перехода в новый статус."""
        if v is not None and info.data.get('status'):
            current_status = TaskStatus(info.data['status'])
            if not current_status.can_transition_to(v):
                raise ValueError(
                    f"Невозможно перейти из статуса {current_status} в {v}"
                )
        return v


class Task(TaskBase):
    """Основная модель задачи для ответов API.

    Включает в себя все базовые поля и добавляет системные поля:
    - id: уникальный идентификатор
    - status: текущий статус
    - updated_at: время последнего обновления
    """
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        description="Уникальный идентификатор задачи"
    )
    status: TaskStatus = Field(
        default=TaskStatus.CREATED,
        description="Текущий статус задачи"
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        description="Время последнего обновления задачи"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Подготовить презентацию",
                "description": "Подготовить презентацию для встречи",
                "status": "created",
                "created_at": "2025-08-21T10:00:00Z",
                "updated_at": None
            }
        }
    )

    def update(self, data: UpdateTaskSchema) -> None:
        """Обновляет поля задачи из схемы обновления.

        Args:
            data: Схема с данными для обновления
        """
        for field, value in data.model_dump(exclude_unset=True).items():
            if value is not None:
                setattr(self, field, value)
        self.updated_at = datetime.utcnow()
