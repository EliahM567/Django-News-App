from django.db.models.signals import post_save
from django.dispatch import receiver

# Models
from django.contrib.auth.models import Group
from .models import User


@receiver(post_save, sender=User)
def assign_user_group(sender, instance, created, **kwargs):
    if created:
        group_name = instance.role.capitalize()

        try:
            group = Group.objects.get(name=group_name)
            instance.groups.add(group)
        except Group.DoesNotExist:
            pass