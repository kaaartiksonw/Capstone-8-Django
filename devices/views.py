from django.db.models import Count, Q
from django.shortcuts import render

from .models import Device


def dashboard(request):
    counts = Device.objects.aggregate(
        total=Count("id"),
        online=Count("id", filter=Q(status=Device.DeviceStatus.ONLINE)),
        offline=Count("id", filter=Q(status=Device.DeviceStatus.OFFLINE)),
        locations=Count("location", distinct=True),
    )
    return render(request, "devices/dashboard.html", {"counts": counts})


def device_list(request):
    search = request.GET.get("search", "").strip()
    device_type = request.GET.get("device_type", "").strip()
    status = request.GET.get("status", "").strip()

    devices = Device.objects.all()

    if search:
        devices = devices.filter(
            Q(device_name__icontains=search)
            | Q(device_id__icontains=search)
            | Q(ip_address__icontains=search)
            | Q(location__icontains=search)
        )

    if device_type in dict(Device.DeviceType.choices):
        devices = devices.filter(device_type=device_type)

    if status in dict(Device.DeviceStatus.choices):
        devices = devices.filter(status=status)

    devices = devices.order_by("device_id")

    context = {
        "devices": devices,
        "search": search,
        "device_type": device_type,
        "status": status,
        "device_types": Device.DeviceType.choices,
        "statuses": Device.DeviceStatus.choices,
    }
    return render(request, "devices/device_list.html", context)
