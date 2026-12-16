
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from rest_framework import status

from rides.models import Ride


User = get_user_model()


@override_settings(ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"])
class RideAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Create two riders and two drivers.
        # Each user must have a unique phone number.

        self.rider = User.objects.create_user(
            username="test_rider",
            password="TestPass123!",
            user_type="RIDER",
            phone_number="+250780000001"
        )

        self.other_rider = User.objects.create_user(
            username="other_rider",
            password="TestPass123!",
            user_type="RIDER",
            phone_number="+250780000002"
        )

        self.driver = User.objects.create_user(
            username="test_driver",
            password="TestPass123!",
            user_type="DRIVER",
            phone_number="+250780000003"
        )

        self.other_driver = User.objects.create_user(
            username="other_driver",
            password="TestPass123!",
            user_type="DRIVER",
            phone_number="+250780000004"
        )

        # Create sample rides.
        self.pending_ride = self.create_ride(
            rider=self.rider,
            status="PENDING"
        )

        self.assigned_ride = self.create_ride(
            rider=self.rider,
            driver=self.driver,
            status="ACCEPTED"
        )

        self.other_driver_ride = self.create_ride(
            rider=self.other_rider,
            driver=self.other_driver,
            status="ACCEPTED"
        )

    def create_ride(self, rider, driver=None, status="PENDING"):
        return Ride.objects.create(
            rider=rider,
            driver=driver,
            pickup_location="Huye Town",
            destination="University of Rwanda",
            status=status
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    # Test 1: Unauthenticated users cannot access rides.
    def test_unauthenticated_user_cannot_view_rides(self):
        response = self.client.get("/api/rides/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # Test 2: Riders can see their own rides only.
    def test_rider_can_view_own_rides(self):
        self.authenticate(self.rider)

        response = self.client.get("/api/rides/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        ride_ids = [ride["id"] for ride in response.data]

        self.assertIn(self.pending_ride.id, ride_ids)
        self.assertIn(self.assigned_ride.id, ride_ids)
        self.assertNotIn(self.other_driver_ride.id, ride_ids)

    # Test 3: Drivers see available rides and their assigned rides.
    def test_driver_can_view_available_and_assigned_rides(self):
        self.authenticate(self.driver)

        response = self.client.get("/api/rides/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        ride_ids = [ride["id"] for ride in response.data]

        self.assertIn(self.pending_ride.id, ride_ids)
        self.assertIn(self.assigned_ride.id, ride_ids)
        self.assertNotIn(self.other_driver_ride.id, ride_ids)

    # Test 4: A rider can create a ride.
    def test_rider_can_create_ride(self):
        self.authenticate(self.rider)

        response = self.client.post(
            "/api/rides/",
            {
                "pickup_location": "Huye Market",
                "destination": "Huye Stadium"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            Ride.objects.filter(rider=self.rider).count(),
            3
        )

    # Test 5: A driver cannot create a ride.
    def test_driver_cannot_create_ride(self):
        self.authenticate(self.driver)

        response = self.client.post(
            "/api/rides/",
            {
                "pickup_location": "Huye Market",
                "destination": "Huye Stadium"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # Test 6: A rider can update their own pending ride.
    def test_rider_can_update_own_pending_ride(self):
        self.authenticate(self.rider)

        response = self.client.patch(
            f"/api/rides/{self.pending_ride.id}/",
            {"destination": "Huye Hospital"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.pending_ride.refresh_from_db()

        self.assertEqual(
            self.pending_ride.destination,
            "Huye Hospital"
        )

    # Test 7: A rider cannot update another rider's ride.
    def test_rider_cannot_update_another_riders_ride(self):
        self.authenticate(self.other_rider)

        response = self.client.patch(
            f"/api/rides/{self.pending_ride.id}/",
            {"destination": "Huye Hospital"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # Test 8: A rider can delete their own pending ride.
    def test_rider_can_delete_own_pending_ride(self):
        self.authenticate(self.rider)

        response = self.client.delete(
            f"/api/rides/{self.pending_ride.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Ride.objects.filter(id=self.pending_ride.id).exists()
        )

    # Test 9: A driver can accept an available ride.
    def test_driver_can_accept_pending_ride(self):
        self.authenticate(self.driver)

        response = self.client.post(
            f"/api/rides/{self.pending_ride.id}/accept/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.pending_ride.refresh_from_db()

        self.assertEqual(
            self.pending_ride.driver,
            self.driver
        )

        self.assertEqual(
            self.pending_ride.status,
            "ACCEPTED"
        )

    # Test 10: Two drivers cannot accept the same ride.
    def test_two_drivers_cannot_accept_same_ride(self):
        self.authenticate(self.driver)

        first_response = self.client.post(
            f"/api/rides/{self.pending_ride.id}/accept/",
            {},
            format="json"
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK
        )

        # A second driver attempts to accept the same ride.
        self.authenticate(self.other_driver)

        second_response = self.client.post(
            f"/api/rides/{self.pending_ride.id}/accept/",
            {},
            format="json"
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.pending_ride.refresh_from_db()

        self.assertEqual(
            self.pending_ride.driver,
            self.driver
        )

    # Test 11: A rider cannot accept a ride as a driver.
    def test_rider_cannot_accept_ride(self):
        self.authenticate(self.rider)

        response = self.client.post(
            f"/api/rides/{self.pending_ride.id}/accept/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # Test 12: An authenticated rider can access ride analytics.
    def test_rider_can_access_ride_analytics(self):
        self.authenticate(self.rider)

        response = self.client.get(
            "/api/analytics/rides-per-hour/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
