from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0028_companydocument_connectshowreel_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="sitesettings",
            name="official_website",
            field=models.URLField(
                blank=True,
                default="https://ambusinessintl.com",
                help_text="Public company website shown on Connect and Contact.",
                verbose_name="Official Website",
            ),
        ),
        migrations.AddField(
            model_name="workitem",
            name="is_public_approved",
            field=models.BooleanField(
                default=False,
                help_text="Only approved items with a viewable output are shown on Work, Connect and Home.",
                verbose_name="Management Approved for Public Display",
            ),
        ),
        migrations.AddField(
            model_name="workitem",
            name="year",
            field=models.PositiveSmallIntegerField(blank=True, null=True, verbose_name="Project Year"),
        ),
        migrations.AddField(
            model_name="workitem",
            name="deliverables_en",
            field=models.CharField(blank=True, default="", max_length=300, verbose_name="Deliverables (EN)"),
        ),
        migrations.AddField(
            model_name="workitem",
            name="deliverables_fa",
            field=models.CharField(blank=True, default="", max_length=300, verbose_name="Deliverables (FA)"),
        ),
        migrations.AddField(
            model_name="workitem",
            name="deliverables_ar",
            field=models.CharField(blank=True, default="", max_length=300, verbose_name="Deliverables (AR)"),
        ),
        migrations.AddField(
            model_name="inquirysubmission",
            name="selected_division",
            field=models.CharField(blank=True, default="", max_length=40, verbose_name="Selected Division"),
        ),
        migrations.AddField(
            model_name="inquirysubmission",
            name="scope_items",
            field=models.JSONField(blank=True, default=list, verbose_name="Structured Scope Items"),
        ),
    ]
