#!/usr/bin/env bash
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput

echo "Creating users..."
python manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from inventory.models import Material, StockEntry

User = get_user_model()

# ── Superuser: jeevankumar ──
if not User.objects.filter(username="jeevankumar").exists():
    User.objects.create_superuser("jeevankumar", "admin@skyparc.com", "Jeevan@123")
    print("Superuser jeevankumar created.")
else:
    print("Superuser jeevankumar already exists.")

# ── Labour user: vairakannu ──
if not User.objects.filter(username="vairakannu").exists():
    labour = User.objects.create_user("vairakannu", "vairakannu@skyparc.com", "Labour@123")
    labour.is_staff = True

    # Material - view only
    mat_ct = ContentType.objects.get_for_model(Material)
    labour.user_permissions.add(Permission.objects.get(codename="view_material", content_type=mat_ct))

    # StockEntry - view only
    stock_ct = ContentType.objects.get_for_model(StockEntry)
    labour.user_permissions.add(Permission.objects.get(codename="view_stockentry", content_type=stock_ct))

    labour.save()
    print("Labour user vairakannu created.")
else:
    print("Labour user vairakannu already exists.")
EOF