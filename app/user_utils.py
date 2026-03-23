from .models import User
from .services.profile_completion import is_profile_fully_complete


def sync_profile_complete(user: User) -> None:
    """Mark complete when name, email, company, and role are all non-empty."""
    user.is_profile_complete = is_profile_fully_complete(user)
