from typing import Any, Dict

from decouple import config


def get_environment_badge() -> Dict[str, Any]:
    """
    Get environment badge configuration for Unfold admin.
    Displays current environment (development, staging, production) in admin.

    Returns:
        Dictionary with badge configuration
    """
    environment = config("ENVIRONMENT", default="development").lower()

    badge_config = {
        "development": {
            "title": "Development",
            "color": "blue",
        },
        "staging": {
            "title": "Staging",
            "color": "orange",
        },
        "production": {
            "title": "Production",
            "color": "red",
        },
    }

    return badge_config.get(environment, badge_config["development"])
