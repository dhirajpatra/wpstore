from django.db import migrations


def update_plan_prices(apps, schema_editor):
    Plan = apps.get_model("subscriptions", "Plan")
    # map existing slugs to new monthly prices
    slug_price = {
        "starter": 1000,
        "business": 2000,
        "enterprise": 3000,
        # additional slugs if used
        "basic": 1000,
        "pro": 2000,
    }
    for slug, price in slug_price.items():
        try:
            plan = Plan.objects.get(slug=slug)
            plan.price = price
            plan.save()
        except Plan.DoesNotExist:
            continue


class Migration(migrations.Migration):

    dependencies = [
        ("subscriptions", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            update_plan_prices, reverse_code=migrations.RunPython.noop
        ),
    ]
