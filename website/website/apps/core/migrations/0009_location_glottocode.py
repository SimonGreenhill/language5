from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0008_family_glottolog_tree'),
    ]

    operations = [
        # old ISO-keyed coordinates are replaced by Glottolog's: run sync_locations after migrating
        migrations.RunSQL('DELETE FROM locations', migrations.RunSQL.noop),
        migrations.RemoveField(model_name='location', name='isocode'),
        migrations.AddField(
            model_name='location',
            name='glottocode',
            field=models.CharField(default='', help_text='Glottolog languoid (set by sync_locations)', max_length=8, unique=True),
            preserve_default=False,
        ),
    ]
