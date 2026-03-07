# Generated manually for billing_cycle

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("subscriptions", "0002_update_plan_prices"),
    ]

    operations = [
        migrations.AddField(
            model_name="subscription",
            name="billing_cycle",
            field=models.CharField(
                choices=[
                    ("monthly", "Monthly"),
                    ("yearly", "Yearly"),
                    ("lifetime", "Lifetime"),
                ],
                default="monthly",
                max_length=20,
            ),
        ),
    ]
