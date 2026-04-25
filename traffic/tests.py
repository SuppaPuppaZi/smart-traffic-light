from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Direction, VehicleType, TrafficHistory, Intersection, PassageDetail, UserProfile
from django.utils import timezone
from datetime import datetime

class DirectionModelTest(TestCase):
    def setUp(self):
        self.direction = Direction.objects.create(
            name="Север",
            description="Северное направление"
        )
    
    def test_direction_creation(self):
        self.assertEqual(self.direction.name, "Север")
        self.assertEqual(self.direction.description, "Северное направление")
        self.assertEqual(str(self.direction), "Север")
    
    def test_direction_verbose_names(self):
        self.assertEqual(Direction._meta.verbose_name, "Направление движения")
        self.assertEqual(Direction._meta.verbose_name_plural, "Направления движения")


class VehicleTypeModelTest(TestCase):
    def setUp(self):
        self.vehicle_type = VehicleType.objects.create(
            name="Легковой",
            average_length=4.5
        )
    
    def test_vehicle_type_creation(self):
        self.assertEqual(self.vehicle_type.name, "Легковой")
        self.assertEqual(self.vehicle_type.average_length, 4.5)
        self.assertEqual(str(self.vehicle_type), "Легковой")


class TrafficHistoryModelTest(TestCase):
    def setUp(self):
        self.direction = Direction.objects.create(name="Юг", description="Южное направление")
        self.history = TrafficHistory.objects.create(
            datetime_on=timezone.now(),
            datetime_off=timezone.now(),
            cars_passed=100,
            cars_waiting=20,
            direction=self.direction
        )
    
    def test_traffic_history_creation(self):
        self.assertEqual(self.history.cars_passed, 100)
        self.assertEqual(self.history.cars_waiting, 20)
        self.assertEqual(self.history.direction.name, "Юг")
    
    def test_string_representation(self):
        self.assertIn("Юг", str(self.history))


class IntersectionModelTest(TestCase):
    def setUp(self):
        self.direction = Direction.objects.create(name="Запад")
        self.history = TrafficHistory.objects.create(
            datetime_on=timezone.now(),
            datetime_off=timezone.now(),
            cars_passed=50,
            cars_waiting=10,
            direction=self.direction
        )
        self.intersection = Intersection.objects.create(
            name="Площадь Ленина",
            address="ул. Ленина, 1",
            traffic_light=self.history
        )
    
    def test_intersection_creation(self):
        self.assertEqual(self.intersection.name, "Площадь Ленина")
        self.assertEqual(self.intersection.address, "ул. Ленина, 1")
        self.assertEqual(str(self.intersection), "Площадь Ленина")


class UserProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123"
        )
    
    def test_user_profile_creation(self):
        self.assertTrue(hasattr(self.user, 'userprofile'))
        self.assertEqual(self.user.userprofile.role, 'analyst')
    
    def test_user_profile_string(self):
        self.assertEqual(str(self.user.userprofile), "testuser - Аналитик")


class ViewsTest(TestCase):
    def setUp(self):
        self.direction = Direction.objects.create(name="Тестовое направление")
        self.client = Client()
        
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123"
        )
        self.user.userprofile.role = 'dispatcher'
        self.user.userprofile.save()
        self.client.login(username="testuser", password="testpass123")

        self.history = TrafficHistory.objects.create(
            datetime_on=timezone.now(),
            datetime_off=timezone.now(),
            cars_passed=100,
            cars_waiting=20,
            direction=self.direction
        )
    
    def test_history_list_view(self):
        response = self.client.get(reverse('history_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'traffic/history_list.html')
    
    def test_direction_list_view(self):
        response = self.client.get(reverse('direction_list'))
        self.assertEqual(response.status_code, 200)
    
    def test_vehicletype_list_view(self):
        response = self.client.get(reverse('vehicletype_list'))
        self.assertEqual(response.status_code, 200)
    
    def test_intersection_list_view(self):
        response = self.client.get(reverse('intersection_list'))
        self.assertEqual(response.status_code, 200)
    
    def test_passagedetail_list_view(self):
        response = self.client.get(reverse('passagedetail_list'))
        self.assertEqual(response.status_code, 200)
    
    def test_create_history_view(self):
        response = self.client.get(reverse('history_create'))
        self.assertEqual(response.status_code, 200)


class AuthenticationTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser2",
            password="testpass123"
        )
    
    def test_login_page(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
    
    def test_successful_login(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser2',
            'password': 'testpass123'
        })
        self.assertRedirects(response, reverse('history_list'))
    
    def test_register_page(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
    
    def test_successful_register(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'newpass123',
            'password2': 'newpass123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())
    
    def test_logout(self):
        self.client.login(username="testuser2", password="testpass123")
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('login'))