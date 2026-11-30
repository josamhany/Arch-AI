"""Request serializers for onboarding endpoints."""

from rest_framework import serializers

from apps.contracts.enums import Level


class OnboardingSubmitSerializer(serializers.Serializer):
    """Validate answers for the active onboarding questionnaire."""

    goals = serializers.CharField(allow_blank=True, required=True)
    self_level = serializers.ChoiceField(choices=[item.value for item in Level])
    answers = serializers.DictField(
        child=serializers.CharField(),
        allow_empty=False,
    )
