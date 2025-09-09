from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operator': '+',
            'result': 15.0
        }
        self.calculation = Calculation.objects.create(**self.calculation_data)
    
    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.calculation_data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['num1'], 10.0)
        self.assertEqual(validated_data['num2'], 5.0)
        self.assertEqual(validated_data['operator'], '+')
        self.assertEqual(validated_data['result'], 15.0)
    
    def test_serializer_invalid_data(self):
        invalid_data = {
            'num1': 'abc',  # Invalid data type
            'num2': 5.0,
            'operator': '+',
            'result': 15.0
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_serializer_representation(self):
        serializer = CalculationSerializer(self.calculation)
        expected_data = {
            'id': self.calculation.id,
            'num1': 10.0,
            'num2': 5.0,
            'operator': '+',
            'result': 15.0,
            'timestamp': serializer.data['timestamp']  # Match existing timestamp
        }
        self.assertEqual(serializer.data['num1'], expected_data['num1'])
        self.assertEqual(serializer.data['num2'], expected_data['num2'])
        self.assertEqual(serializer.data['operator'], expected_data['operator'])
        self.assertEqual(serializer.data['result'], expected_data['result'])