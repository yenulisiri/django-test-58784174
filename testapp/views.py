from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    """
    API endpoints for performing calculations.
    """

    result = 0.0  # Store the current calculation result

    def get(self, request):
        """
        Returns the current result and a list of recent calculations.
        """
        calculations = Calculation.objects.all().order_by('-timestamp')[:5]  # Get last 5 calculations
        serializer = CalculationSerializer(calculations, many=True)
        return Response({
            'current_result': self.result,
            'recent_calculations': serializer.data
        }, status=status.HTTP_200_OK)


    def post(self, request):
        """
        Performs a calculation based on the provided data.
        """
        operator = request.data.get('operator')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operator, num1, num2]):
            return Response({'error': 'Missing parameters'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({'error': 'Invalid number format'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            if operator == 'add':
                result = num1 + num2
                op_symbol = "+"
            elif operator == 'subtract':
                result = num1 - num2
                op_symbol = "-"
            elif operator == 'multiply':
                result = num1 * num2
                op_symbol = "*"
            elif operator == 'divide':
                if num2 == 0:
                    return Response({'error': 'Division by zero'}, status=status.HTTP_400_BAD_REQUEST)
                result = num1 / num2
                op_symbol = "/"
            else:
                return Response({'error': 'Invalid operator'}, status=status.HTTP_400_BAD_REQUEST)

            self.result = result  # Update the current result

            calculation_data = {
                'num1': num1,
                'num2': num2,
                'operator': op_symbol,
                'result': result
            }

            serializer = CalculationSerializer(data=calculation_data)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    'result': result,
                    'message': f'{num1} {op_symbol} {num2} = {result}'
                }, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request):
        """
        Resets the calculator state by setting the stored result to 0.0.
        """
        self.result = 0.0
        return Response({'message': 'Calculator cleared'}, status=status.HTTP_200_OK)