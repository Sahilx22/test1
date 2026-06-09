# Import all models here so SQLAlchemy registers them with Base before create_all()
from app.models.user import User  # noqa: F401
from app.models.task import Task  # noqa: F401
