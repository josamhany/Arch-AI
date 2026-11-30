"""Account lifecycle signals for learner profiles."""

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile, User


@receiver(post_save, sender=User, dispatch_uid="accounts.create_profile")
def create_profile(sender, instance: User, created: bool, **kwargs) -> None:
    """Create the profile in the same transaction as a new user."""
    if created:
        Profile.objects.get_or_create(user=instance)
