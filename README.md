# NetPulse Django Backend

Independent Django 6 implementation for the NetPulse network-monitoring capstone. It manages network devices through the Django ORM and Django Admin. No frontend, REST API, external database, seed data, Docker, or integration with another NetPulse application is included.

## Prerequisites

- Python 3.12 or later
- VS Code
- PowerShell on Windows, or a Bash-compatible shell on Linux

## Setup

From the workspace root:

### Linux

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8085
```

### Windows PowerShell

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8085
```

If PowerShell blocks activation, the current user execution policy can be changed for the PowerShell session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Deactivate the environment with:

```bash
deactivate
```

Open `http://127.0.0.1:8085/admin/` for Django Admin after creating an administrator account.

## Django ORM

`Device` is defined in `devices/models.py`. Create and query devices from the Django shell:

```bash
python manage.py shell
```

```python
from devices.models import Device

Device.objects.create(
    device_id="RT-001",
    device_name="Core Router",
    device_type=Device.DeviceType.ROUTER,
    ip_address="192.168.1.1",
    location="Server Room",
)

Device.objects.all()
Device.objects.filter(status=Device.DeviceStatus.ONLINE)
Device.objects.get(device_id="RT-001")
```

Field details:

- `device_id`: unique text identifier, maximum 20 characters
- `device_name`: human-readable name, maximum 100 characters
- `device_type`: Router, Switch, or Server
- `ip_address`: IPv4 or IPv6 address
- `status`: Online or Offline, defaulting to Online
- `location`: location text, maximum 100 characters
- `created_at`: automatically set when the record is created

## Migrations

Create and apply migrations with:

```bash
python manage.py makemigrations
python manage.py migrate
```

Useful validation commands:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

## Django Admin

Create an administrator interactively:

```bash
python manage.py createsuperuser
```

Enter your chosen username, email address, and password at the prompts. Credentials are not stored in this project or README. Do not run this command with hardcoded credentials.

The Device admin supports:

- List display for ID, name, type, IP address, status, and location
- Search by device ID, name, and IP address
- Filters for device type and status
- Ordering by device ID
- Default Django Admin create, view, edit, and delete operations

## Seed data

Populate the database with exactly 15 predefined NetPulse devices:

```bash
python manage.py seed_devices
```

The command creates 5 Routers, 5 Switches, and 5 Servers across Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai. It creates 11 Online and 4 Offline devices. It uses `get_or_create(device_id=...)`, so rerunning it does not duplicate or overwrite records.

On an otherwise fresh database it reports:

- Created: 15
- Existing seed devices: 0
- Existing before run: 0
- Current total: 15

Rerunning it reports 0 created and 15 existing seed devices. Existing learner-created records remain untouched and are included in the current total.

## Django ORM and SQL

Run the interactive shell:

```bash
python manage.py shell
```

Useful demonstrations:

```python
from devices.models import Device

Device.objects.all()
Device.objects.count()
Device.objects.filter(status="Online")
Device.objects.filter(device_type="Router")
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="Core")
```

A Django QuerySet is a lazy database query: it is usually translated and executed when iterated or evaluated. `all()` maps to a `SELECT` over the table, `filter()` adds `WHERE` clauses, `count()` maps to a SQL aggregate count, and `__icontains` maps to a case-insensitive containment lookup.

## MTV request flow

Browser → URL route → Django view → Device model and ORM → SQLite database → template rendering → browser response.

No seed data is created automatically during migrations or tests. Tests use an isolated temporary database and do not modify real learner records.

## Verification and screenshot checklist

1. Start Django: `python manage.py runserver 127.0.0.1:8085`
2. Open `/` and verify dynamic totals and 5 locations after seeding a fresh database.
3. Open `/devices/` and verify the inventory table, status badges, and created dates.
4. Search for a name, ID, IP address, or location.
5. Filter by device type and status, then use Clear.
6. Open `/admin/`, search devices, and verify type/status filters and editing.
7. Follow `Add Device` and verify it opens Django Admin's device creation page.
8. Capture screenshots of the overview, inventory, filtered inventory, and Django Admin device list.

## Tests

Run all Django tests:

```bash
python manage.py check
python manage.py test
```

The seed tests are isolated and verify idempotency, preservation of existing records, fixed counts, dashboard counts, and server-side filters.
