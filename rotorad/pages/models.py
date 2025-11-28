from django.db import models
from django.utils.timezone import now


class RotationTracker(models.Model):
    last_rotated = models.DateTimeField(default=now)

    @classmethod
    def update_rotation(cls):
        obj, _ = cls.objects.get_or_create(id=1)
        obj.last_rotated = now()
        obj.save()

    @classmethod
    def last_rotation(cls):
        obj = cls.objects.first()
        return obj.last_rotated if obj else None

    class Meta:
        db_table = "rotation_tracker"


class RadCheck(models.Model):
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=64)
    attribute = models.CharField(max_length=64)
    op = models.CharField(max_length=2)
    value = models.CharField(max_length=253)

    class Meta:
        managed = False
        db_table = "radcheck"
