from django.core.exceptions import ValidationError
from django.utils import timezone

def validate_past_date(value):
    now = timezone.now()

    if value.date() > now.date():
        raise ValidationError(
            'Дата не может быть в будущем. Введите корректную дату.'
        )

def validate_more_zero(value):
    if value < 1 :
        raise ValidationError(
            'Число должно быть больше нуля.'
        )
