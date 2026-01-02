# logs/utils.py
from .models import UserActionLog


def log_user_action(user, action, details=""):
    log_entry = UserActionLog(
        user=user,
        action=action,
        details=details
    )
    log_entry.save()
