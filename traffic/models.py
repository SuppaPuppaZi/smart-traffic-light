from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Direction(models.Model):
    name = models.CharField(max_length=100, verbose_name="Направление")
    description = models.TextField(blank=True, verbose_name="Описание")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Направление движения"
        verbose_name_plural = "Направления движения"


class TrafficHistory(models.Model):
    datetime_on = models.DateTimeField(verbose_name="Дата и время включения")
    datetime_off = models.DateTimeField(verbose_name="Дата и время выключения")
    cars_passed = models.IntegerField(verbose_name="Количество проехавших автомобилей")
    cars_waiting = models.IntegerField(verbose_name="Количество автомобилей в ожидании")

    direction = models.ForeignKey(Direction, on_delete=models.CASCADE, verbose_name="Направление движения")

    def __str__(self):
        return f"Светофор {self.direction} с {self.datetime_on} по {self.datetime_off}"

    class Meta:
        verbose_name = "История работы светофора"
        verbose_name_plural = "Истории работы светофора"


class VehicleType(models.Model):
    name = models.CharField(max_length=50, verbose_name="Тип ТС")
    average_length = models.FloatField(verbose_name="Средняя длина (м)")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Тип транспортного средства"
        verbose_name_plural = "Типы транспортных средств"


class Intersection(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название перекрестка")
    address = models.TextField(verbose_name="Адрес")
    traffic_light = models.ForeignKey(TrafficHistory, on_delete=models.CASCADE, verbose_name="Светофор")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Перекресток"
        verbose_name_plural = "Перекрестки"


class PassageDetail(models.Model):
    history = models.ForeignKey(TrafficHistory, on_delete=models.CASCADE, verbose_name="История работы")
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.CASCADE, verbose_name="Тип ТС")
    count = models.IntegerField(verbose_name="Количество")

    def __str__(self):
        return f"{self.history} - {self.vehicle_type}: {self.count}"

    class Meta:
        verbose_name = "Деталь проезда"
        verbose_name_plural = "Детали проезда"


class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Администратор'),
        ('dispatcher', 'Диспетчер'),
        ('analyst', 'Аналитик'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, verbose_name="Роль", default='analyst')

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    elif not hasattr(instance, 'userprofile'):
        # Если профиль не существует, создаем его
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()
