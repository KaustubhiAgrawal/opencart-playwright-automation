import uuid


def new_user(password):
    """A brand-new, unique user, so tests never collide (important for parallel runs)."""
    token = uuid.uuid4().hex[:8]
    return {
        "first_name": "Test",
        "last_name": f"User{token}",
        "email": f"qa_{token}@example.com",
        "telephone": "9876543210",
        "password": password,
    }
