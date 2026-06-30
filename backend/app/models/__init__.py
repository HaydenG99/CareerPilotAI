"""ORM models package.

Importing this package registers every model class on the shared metadata so a
single ``Base.metadata.create_all`` call builds the full schema.
"""

from app.models.application import Application
from app.models.education import Education
from app.models.experience import Bullet, Experience
from app.models.project import Project
from app.models.resume import Resume
from app.models.skill import Skill

__all__ = [
    "Application",
    "Bullet",
    "Education",
    "Experience",
    "Project",
    "Resume",
    "Skill",
]
