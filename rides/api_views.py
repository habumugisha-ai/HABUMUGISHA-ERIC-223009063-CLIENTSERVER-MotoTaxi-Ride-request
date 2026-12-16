
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import Count, Q
from django.db.models.functions import TruncHour

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Ride, Payment
from .serializers import RideSerializer, PaymentSerializer


class RideListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.user_type == 'RIDER':
            rides = Ride.objects.filter(rider=request.user)

        elif request.user.user_type == 'DRIVER':
            rides = Ride.objects.filter(
                Q(status='PENDING', driver__isnull=True) |
                Q(driver=request.user)
            )

        else:
            return Response(
                {'error': 'Invalid user role.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = RideSerializer(rides, many=True)
        return Response(serializer.data)

    def post(self, request):
        if request.user.user_type != 'RIDER':
            return Response(
                {'error': 'Only riders can request rides.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = RideSerializer(data=request.data)

        if serializer.is_valid():
            ride = serializer.save(rider=request.user)
            return Response(
                RideSerializer(ride).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class RideDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_ride(self, request, ride_id):
        if request.user.user_type == 'RIDER':
            return get_object_or_404(
                Ride, id=ride_id, rider=request.user
            )

        if request.user.user_type == 'DRIVER':
            return get_object_or_404(
                Ride, id=ride_id, driver=request.user
            )

        return None

    def patch(self, request, ride_id):
        ride = self.get_ride(request, ride_id)

        if ride is None:
            return Response(
                {'error': 'Invalid user role.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if request.user.user_type != 'RIDER' or ride.status != 'PENDING':
            return Response(
                {'error': 'Only the rider can edit a pending ride.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = RideSerializer(
            ride, data=request.data, partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, ride_id):
        ride = self.get_ride(request, ride_id)

        if ride is None:
            return Response(
                {'error': 'Invalid user role.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if request.user.user_type != 'RIDER' or ride.status != 'PENDING':
            return Response(
                {'error': 'Only the rider can delete a pending ride.'},
                status=status.HTTP_403_FORBIDDEN
            )

        ride.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PaymentListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.user_type == 'RIDER':
            payments = Payment.objects.filter(rider=request.user)

        elif request.user.user_type == 'DRIVER':
            payments = Payment.objects.filter(
                ride__driver=request.user
            )

        else:
            return Response(
                {'error': 'Invalid user role.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)

    def post(self, request):
        if request.user.user_type != 'RIDER':
            return Response(
                {'error': 'Only riders can create payments.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = PaymentSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        ride = serializer.validated_data['ride']

        if ride.rider_id != request.user.id:
            return Response(
                {'error': 'You cannot pay for another rider’s ride.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if ride.fare_status != 'ACCEPTED' or ride.proposed_fare is None:
            return Response(
                {'error': 'The ride fare must be accepted first.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if Payment.objects.filter(ride=ride).exists():
            return Response(
                {'error': 'A payment already exists for this ride.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        payment = serializer.save(
            rider=request.user,
            amount=ride.proposed_fare
        )

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED
        )


class RideAnalyticsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.is_staff:
            rides = Ride.objects.all()

        elif request.user.user_type == 'RIDER':
            rides = Ride.objects.filter(rider=request.user)

        elif request.user.user_type == 'DRIVER':
            rides = Ride.objects.filter(driver=request.user)

        else:
            return Response(
                {'error': 'You do not have permission to view analytics.'},
                status=status.HTTP_403_FORBIDDEN
            )

        rides_per_hour = (
            rides.annotate(hour=TruncHour('requested_at'))
            .values('hour')
            .annotate(total_rides=Count('id'))
            .order_by('hour')
        )

        return Response(list(rides_per_hour))

class RideAcceptAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, ride_id):
        if request.user.user_type != 'DRIVER':
            return Response(
                {'error': 'Only drivers can accept rides.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Confirm that the ride exists.
        get_object_or_404(Ride, id=ride_id)

        # Conditional database update: only one driver can win.
        updated = Ride.objects.filter(
            id=ride_id,
            status='PENDING',
            driver__isnull=True
        ).update(
            driver=request.user,
            status='ACCEPTED'
        )

        if updated == 0:
            return Response(
                {
                    'error': (
                        'This ride has already been accepted '
                        'or is no longer available.'
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        ride = Ride.objects.get(id=ride_id)

        return Response(
            {
                'message': 'Ride accepted successfully.',
                'ride': RideSerializer(ride).data
            },
            status=status.HTTP_200_OK
        )
