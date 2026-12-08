from django.db import migrations


def prune(apps, schema_editor):
    """Drop reversion history of the ISO-keyed locations deleted in 0009"""
    ContentType = apps.get_model('contenttypes', 'ContentType')
    Version = apps.get_model('reversion', 'Version')
    Location = apps.get_model('core', 'Location')
    ct = ContentType.objects.filter(app_label='core', model='location').first()
    if ct:
        live = [str(pk) for pk in Location.objects.values_list('pk', flat=True)]
        Version.objects.filter(content_type=ct).exclude(object_id__in=live).delete()
        apps.get_model('reversion', 'Revision').objects.filter(version__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0009_location_glottocode'),
        ('contenttypes', '0002_remove_content_type_name'),
        ('reversion', '0002_add_index_on_version_for_content_type_and_db'),
    ]

    operations = [
        migrations.RunPython(prune, migrations.RunPython.noop),
    ]
