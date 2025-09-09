from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
    
    def test_get_endpoint(self):
        Calculation.objects.create(num1=5, num2=3, operator='+', result=8)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('current_result', response.data)
        self.assertIn('recent_calculations', response.data)
        self.assertEqual(len(response.data['recent_calculations']), 1)
        self.assertEqual(response.data['current_result'], 0.0)  # Initialized in the view

    def test_post_endpoint_addition(self):
        data = {'num1': 5, 'num2': 3, 'operator': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 8.0)

    def test_post_endpoint_subtraction(self):
        data = {'num1': 10, 'num2': 4, 'operator': 'subtract'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 6.0)

    def test_post_endpoint_multiplication(self):
        data = {'num1': 7, 'num2': 8, 'operator': 'multiply'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 56.0)

    def test_post_endpoint_division(self):
        data = {'num1': 15, 'num2': 3, 'operator': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_division_by_zero(self):
        data = {'num1': 10, 'num2': 0, 'operator': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Division by zero')

    def test_post_endpoint_decimal_numbers(self):
        data = {'num1': 2.5, 'num2': 3.7, 'operator': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 6.2)

    def test_post_endpoint_large_numbers(self):
        data = {'num1': 999999, 'num2': 1, 'operator': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 1000000.0)

    def test_post_endpoint_invalid_operator(self):
        data = {'num1': 5, 'num2': 3, 'operator': 'invalid'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operator')

    def test_post_endpoint_missing_parameters(self):
        data = {'num1': 5, 'operator': 'add'}  # Missing num2
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing parameters')

    def test_delete_endpoint(self):
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Calculator cleared')

        response_get = self.client.get(self.calculate_url)
        self.assertEqual(response_get.data['current_result'], 0.0)

    def test_post_endpoint_negative_numbers(self):
        data = {'num1': -5, 'num2': 3, 'operator': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -2.0)

    def test_sequential_operations(self):
        data1 = {'num1': 5, 'num2': 3, 'operator': 'add'}
        response1 = self.client.post(self.calculate_url, data1)
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        self.assertEqual(response1.data['result'], 8.0)

        data2 = {'num1': 8, 'num2': 2, 'operator': 'subtract'}
        response2 = self.client.post(self.calculate_url, data2)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.data['result'], 6.0)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.data['current_result'], 6.0)