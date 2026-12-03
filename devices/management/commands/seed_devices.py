from django.core.management.base import BaseCommand

from devices.models import Device


DEVICE_DATA = (
    {"device_id": "RTR-CHN-001", "device_name": "Chennai Core Router", "device_type": "Router", "ip_address": "10.10.1.1", "status": "Online", "location": "Chennai"},
    {"device_id": "RTR-BLR-002", "device_name": "Bengaluru Edge Router", "device_type": "Router", "ip_address": "10.10.2.1", "status": "Online", "location": "Bengaluru"},
    {"device_id": "RTR-HYD-003", "device_name": "Hyderabad Access Router", "device_type": "Router", "ip_address": "10.10.3.1", "status": "Offline", "location": "Hyderabad"},
    {"device_id": "RTR-CBE-004", "device_name": "Coimbatore Branch Router", "device_type": "Router", "ip_address": "10.10.4.1", "status": "Online", "location": "Coimbatore"},
    {"device_id": "RTR-MUM-005", "device_name": "Mumbai WAN Router", "device_type": "Router", "ip_address": "10.10.5.1", "status": "Online", "location": "Mumbai"},
    {"device_id": "SWT-CHN-001", "device_name": "Chennai Distribution Switch", "device_type": "Switch", "ip_address": "10.20.1.10", "status": "Online", "location": "Chennai"},
    {"device_id": "SWT-BLR-002", "device_name": "Bengaluru Access Switch", "device_type": "Switch", "ip_address": "10.20.2.10", "status": "Online", "location": "Bengaluru"},
    {"device_id": "SWT-HYD-003", "device_name": "Hyderabad Core Switch", "device_type": "Switch", "ip_address": "10.20.3.10", "status": "Offline", "location": "Hyderabad"},
    {"device_id": "SWT-CBE-004", "device_name": "Coimbatore Floor Switch", "device_type": "Switch", "ip_address": "10.20.4.10", "status": "Online", "location": "Coimbatore"},
    {"device_id": "SWT-MUM-005", "device_name": "Mumbai Aggregation Switch", "device_type": "Switch", "ip_address": "10.20.5.10", "status": "Online", "location": "Mumbai"},
    {"device_id": "SRV-CHN-001", "device_name": "Chennai Application Server", "device_type": "Server", "ip_address": "10.30.1.20", "status": "Online", "location": "Chennai"},
    {"device_id": "SRV-BLR-002", "device_name": "Bengaluru Database Server", "device_type": "Server", "ip_address": "10.30.2.20", "status": "Offline", "location": "Bengaluru"},
    {"device_id": "SRV-HYD-003", "device_name": "Hyderabad File Server", "device_type": "Server", "ip_address": "10.30.3.20", "status": "Online", "location": "Hyderabad"},
    {"device_id": "SRV-CBE-004", "device_name": "Coimbatore Backup Server", "device_type": "Server", "ip_address": "10.30.4.20", "status": "Offline", "location": "Coimbatore"},
    {"device_id": "SRV-MUM-005", "device_name": "Mumbai Monitoring Server", "device_type": "Server", "ip_address": "10.30.5.20", "status": "Online", "location": "Mumbai"},
)


class Command(BaseCommand):
    help = "Seed the NetPulse database with 15 predefined devices without overwriting existing records"

    def handle(self, *args, **options):
        existing_before = Device.objects.count()
        created_count = 0
        existing_seed_count = 0

        for device in DEVICE_DATA:
            _, created = Device.objects.get_or_create(
                device_id=device["device_id"],
                defaults={key: value for key, value in device.items() if key != "device_id"},
            )
            if created:
                created_count += 1
            else:
                existing_seed_count += 1

        current_total = Device.objects.count()

        self.stdout.write(self.style.SUCCESS(
            f"Created: {created_count}; Existing seed devices: {existing_seed_count}; "
            f"Existing before run: {existing_before}; Current total: {current_total}"
        ))
