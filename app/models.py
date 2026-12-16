"""Task model.

Upstream stored tasks in a module-level Python list (in-memory, lost on
restart, O(n) lookup). This fork persists them in SQLite via Flask-SQLAlchemy,
so data survives restarts and primary-key lookup is O(1)-ish via the index.

Upstream: miguelgrinberg/REST-tutorial (rest-server-v2.py)
Author: Miguel Grinberg
License: MIT (see LICENSE)
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(500), default="", nullable=False)
    done = db.Column(db.Boolean, default=False, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "done": self.done,
        }
