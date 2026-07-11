from app import db
from flask_login import UserMixin


# ─────────────────────────────────────────────
#  MRO — METHOD RESOLUTION ORDER DEMONSTRATION
# ─────────────────────────────────────────────
#
#  Python uses the C3 Linearization algorithm to determine
#  the order in which classes are searched for a method.
#
#  Class hierarchy:
#
#       BaseEntity
#           │
#      TimestampMixin
#           │
#       UserMixin  (from flask_login)
#           │
#          User
#
#  MRO for User:
#  User → TimestampMixin → BaseEntity → UserMixin → db.Model → object

class BaseEntity:
    """
    Level 1 — Base class for all models.
    Provides a shared __repr__ method.
    """
    def __repr__(self):
        return f"<{self.__class__.__name__} id={getattr(self, 'id', '?')}>"

    def describe(self):
        return "I am a BaseEntity"


class TimestampMixin(BaseEntity):
    """
    Level 2 — Adds created_at timestamp to any model that inherits it.
    Inherits from BaseEntity.
    When describe() is called on User, Python searches:
      User → TimestampMixin → BaseEntity
    TimestampMixin overrides describe() so it gets called first.
    """
    from datetime import datetime
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def describe(self):
        # super() calls the next class in MRO → BaseEntity.describe()
        parent = super().describe()
        return f"{parent} + I have a timestamp"


# ─────────────────────────────────────────────
#  USER MODEL
# ─────────────────────────────────────────────
#
#  Inherits from:
#    TimestampMixin  → gives created_at and MRO chain
#    db.Model        → gives SQLAlchemy ORM features
#    UserMixin       → gives Flask-Login methods:
#                      is_authenticated, is_active,
#                      is_anonymous, get_id()
#
#  MRO: User → TimestampMixin → BaseEntity → db.Model → UserMixin → object

class User(TimestampMixin, db.Model, UserMixin):
    __tablename__ = "users"

    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80),  nullable=False, unique=True)
    email    = db.Column(db.String(120), nullable=False, unique=True)
    password = db.Column(db.String(200), nullable=False)

    def to_dict(self):
        """Expose model as JSON-safe dictionary for the API endpoint."""
        return {
            "id":         self.id,
            "username":   self.username,
            "email":      self.email,
            "created_at": str(self.created_at)
        }

    def describe(self):
        # MRO: User.describe() → calls super() → TimestampMixin.describe()
        #      → calls super() → BaseEntity.describe()
        parent = super().describe()
        return f"{parent} + I am a User"


# ─────────────────────────────────────────────
#  MRO DEMO — run this to see the chain in action
# ─────────────────────────────────────────────
#
#  >>> from models import User
#  >>> print(User.mro())
#  [User, TimestampMixin, BaseEntity, db.Model, UserMixin, object]
#
#  >>> u = User(username="Lenox", email="l@l.com", password="hashed")
#  >>> print(u.describe())
#  "I am a BaseEntity + I have a timestamp + I am a User"
