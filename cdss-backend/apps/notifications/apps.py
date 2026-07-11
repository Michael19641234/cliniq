import os
import sys

from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.notifications"
    label = "notifications"

    def ready(self):
        argv = sys.argv
        is_manage_py = bool(argv) and argv[0].endswith("manage.py")
        is_runserver = is_manage_py and len(argv) > 1 and argv[1] == "runserver"

        if is_manage_py and not is_runserver:
            return  # skip for test/migrate/shell/etc.
        if is_runserver and os.environ.get("RUN_MAIN") != "true":
            return  # skip the autoreloader's watcher parent process

        self._start_scheduler()

    def _start_scheduler(self):
        # Import lazily so `APScheduler` isn't required just to load Django
        # settings (e.g. for management commands that exit before this runs).
        from apscheduler.schedulers.background import BackgroundScheduler

        from apps.notifications.scheduler import check_and_send_reminders

        scheduler = BackgroundScheduler(daemon=True)
        scheduler.add_job(
            check_and_send_reminders, "interval", minutes=1, id="medication_reminders", replace_existing=True
        )
        scheduler.start()
