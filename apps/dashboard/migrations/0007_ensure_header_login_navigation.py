from django.db import migrations


LOGIN_URL = "/conta/entrar/"


def ensure_header_login_navigation(apps, schema_editor):
    NavigationItem = apps.get_model("dashboard", "NavigationItem")
    header_items = NavigationItem.objects.filter(location="HEADER")

    if header_items.filter(url=LOGIN_URL).exists() or header_items.filter(text__iexact="Login").exists():
        return

    NavigationItem.objects.get_or_create(
        location="HEADER",
        url=LOGIN_URL,
        defaults={
            "text": "Login",
            "order": 8,
            "active": True,
            "new_tab": False,
        },
    )


class Migration(migrations.Migration):
    dependencies = [
        ("dashboard", "0006_seed_cms_foundation"),
    ]

    operations = [
        migrations.RunPython(ensure_header_login_navigation, migrations.RunPython.noop),
    ]
