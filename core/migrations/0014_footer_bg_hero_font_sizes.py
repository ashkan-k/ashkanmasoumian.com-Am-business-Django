# Footer background controls + hero heading/tagline font sizes.
# Also clear leftover "About Us" eyebrows on the second Home About block.

from django.db import migrations, models


_ABOUT_US_DEFAULTS = {
    "about us",
    "درباره ما",
    "من نحن",
}


def clear_about_home_eyebrows(apps, schema_editor):
    SectionStyle = apps.get_model("core", "SectionStyle")
    for style in SectionStyle.objects.filter(section="about_home"):
        changed = []
        for field in ("subheading_en", "subheading_fa", "subheading_ar"):
            value = (getattr(style, field, "") or "").strip()
            if value.lower() in _ABOUT_US_DEFAULTS or value in _ABOUT_US_DEFAULTS:
                setattr(style, field, "")
                changed.append(field)
        if changed:
            style.save(update_fields=changed)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0013_section_colors_and_empty_price"),
    ]

    operations = [
        migrations.AddField(
            model_name="sitesettings",
            name="footer_background_color",
            field=models.CharField(
                blank=True,
                default="#f7f4ef",
                help_text="Background colour of the site footer",
                max_length=50,
                verbose_name="Footer Background Colour",
            ),
        ),
        migrations.AddField(
            model_name="sitesettings",
            name="footer_show_pattern",
            field=models.BooleanField(
                default=True,
                help_text="Decorative geometric texture on the footer",
                verbose_name="Show Footer Pattern",
            ),
        ),
        migrations.AddField(
            model_name="herosection",
            name="heading_font_size",
            field=models.PositiveIntegerField(
                default=85,
                help_text="Desktop size for the main hero heading (e.g. AM BUSINESS). Mobile scales down automatically.",
                verbose_name="Heading Font Size (px)",
            ),
        ),
        migrations.AddField(
            model_name="herosection",
            name="subheading_font_size",
            field=models.PositiveIntegerField(
                default=53,
                help_text="Desktop size for the hero tagline under the heading. Mobile scales down automatically.",
                verbose_name="Subheading Font Size (px)",
            ),
        ),
        migrations.AlterField(
            model_name="sectionstyle",
            name="section",
            field=models.CharField(
                choices=[
                    ("countdown", "Home Intro (below Hero)"),
                    ("pricing", "Pricing"),
                    ("features", "More Features"),
                    ("testimonials", "Testimonials"),
                    ("why", "Why AM Business"),
                    ("team", "Team"),
                    ("services", "Services"),
                    ("about_home", "Home About (second block)"),
                    ("newsletter", "Newsletter"),
                ],
                max_length=50,
                unique=True,
                verbose_name="Section",
            ),
        ),
        migrations.RunPython(clear_about_home_eyebrows, migrations.RunPython.noop),
    ]
