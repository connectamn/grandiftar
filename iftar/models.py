from django.db import models


class Placeholder(models.Model):
    """No database models are required for this system.

    This placeholder keeps Django happy if migrations are run, but is unused.
    """

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        verbose_name = "Placeholder"
        verbose_name_plural = "Placeholders"

