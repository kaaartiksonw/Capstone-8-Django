from django.contrib import admin
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from io import StringIO

from .models import Device


class DeviceModelTests(TestCase):
    def setUp(self):
        self.device = Device.objects.create(
            device_id="RT-001",
            device_name="Core Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="192.168.1.1",
            location="Server Room",
        )

    def test_status_defaults_to_online(self):
        self.assertEqual(self.device.status, Device.DeviceStatus.ONLINE)

    def test_device_id_must_be_unique(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Device.objects.create(
                device_id="RT-001",
                device_name="Duplicate Router",
                device_type=Device.DeviceType.ROUTER,
                ip_address="192.168.1.2",
                location="Server Room",
            )

    def test_string_representation(self):
        self.assertEqual(str(self.device), "RT-001 - Core Router")


class DeviceAdminTests(TestCase):
    def test_device_is_registered(self):
        self.assertIn(Device, admin.site._registry)


class DeviceFrontendTests(TestCase):
    def setUp(self):
        self.router = Device.objects.create(
            device_id="RT-001",
            device_name="Core Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="192.168.1.1",
            status=Device.DeviceStatus.ONLINE,
            location="Server Room",
        )
        self.server = Device.objects.create(
            device_id="SV-002",
            device_name="Database Server",
            device_type=Device.DeviceType.SERVER,
            ip_address="10.0.0.20",
            status=Device.DeviceStatus.OFFLINE,
            location="Data Center",
        )

    def test_dashboard_counts(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["counts"]["total"], 2)
        self.assertEqual(response.context["counts"]["online"], 1)
        self.assertEqual(response.context["counts"]["offline"], 1)
        self.assertEqual(response.context["counts"]["locations"], 2)

    def test_inventory_lists_devices(self):
        response = self.client.get("/devices/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "RT-001")
        self.assertContains(response, "SV-002")

    def test_inventory_searches_name_id_ip_and_location(self):
        searches = ("Database", "RT-001", "10.0.0.20", "Server Room")

        for search in searches:
            with self.subTest(search=search):
                response = self.client.get("/devices/", {"search": search})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["devices"])

    def test_inventory_filters_device_type_and_status(self):
        response = self.client.get(
            "/devices/",
            {"device_type": "Router", "status": "Online"},
        )

        devices = list(response.context["devices"])
        self.assertEqual(devices, [self.router])

    def test_inventory_empty_state(self):
        response = self.client.get("/devices/", {"search": "No matching device"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No devices found")


class SeedDevicesTests(TestCase):
    def run_seed(self):
        output = StringIO()
        call_command("seed_devices", stdout=output)
        return output.getvalue()

    def test_seed_creates_exact_counts_and_is_idempotent(self):
        self.run_seed()

        self.assertEqual(Device.objects.count(), 15)
        self.assertEqual(Device.objects.filter(status="Online").count(), 11)
        self.assertEqual(Device.objects.filter(status="Offline").count(), 4)
        self.assertEqual(Device.objects.values("location").distinct().count(), 5)
        self.assertEqual(Device.objects.filter(device_type="Router").count(), 5)
        self.assertEqual(Device.objects.filter(device_type="Switch").count(), 5)
        self.assertEqual(Device.objects.filter(device_type="Server").count(), 5)

        output = self.run_seed()
        self.assertIn("Created: 0", output)
        self.assertEqual(Device.objects.count(), 15)

    def test_seed_preserves_existing_custom_record(self):
        custom = Device.objects.create(
            device_id="CUSTOM-001",
            device_name="Learner Test Firewall",
            device_type=Device.DeviceType.ROUTER,
            ip_address="172.16.0.1",
            status=Device.DeviceStatus.ONLINE,
            location="Chennai",
        )

        self.run_seed()

        self.assertTrue(Device.objects.filter(pk=custom.pk).exists())
        self.assertEqual(Device.objects.get(pk=custom.pk).device_name, "Learner Test Firewall")
        self.assertEqual(Device.objects.count(), 16)

    def test_seeded_dashboard_counts_and_filters(self):
        self.run_seed()

        dashboard = self.client.get("/")
        self.assertEqual(dashboard.context["counts"]["total"], 15)
        self.assertEqual(dashboard.context["counts"]["online"], 11)
        self.assertEqual(dashboard.context["counts"]["offline"], 4)
        self.assertEqual(dashboard.context["counts"]["locations"], 5)

        inventory = self.client.get("/devices/", {"status": "Offline", "device_type": "Server"})
        self.assertEqual(inventory.context["devices"].count(), 2)

        location = self.client.get("/devices/", {"search": "Chennai"})
        self.assertEqual(location.context["devices"].count(), 3)

        name = self.client.get("/devices/", {"search": "Core"})
        self.assertTrue(name.context["devices"])
