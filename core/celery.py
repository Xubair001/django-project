import os

from celery import Celery
from decouple import config

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

app = Celery("django_project")

# Load configuration from Django settings
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discover tasks from all registered Django apps
app.autodiscover_tasks()

# Configure broker and result backend
app.conf.broker_url = config(
    "CELERY_BROKER_URL", default="redis://localhost:6379/0"
)
app.conf.result_backend = config(
    "CELERY_RESULT_BACKEND", default="redis://localhost:6379/0"
)

# Additional Celery settings
app.conf.task_serializer = "json"
app.conf.accept_content = ["json"]
app.conf.result_serializer = "json"
app.conf.timezone = "UTC"
app.conf.enable_utc = True
app.conf.task_track_started = True
app.conf.task_time_limit = 30 * 60  # Hard time limit of 30 minutes
app.conf.task_soft_time_limit = 25 * 60  # Soft time limit of 25 minutes


@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery setup."""
    print(f"Request: {self.request!r}")
