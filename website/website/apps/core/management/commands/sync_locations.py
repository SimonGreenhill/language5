from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from reversion import revisions as reversion

from website.apps.core.management.commands.sync_classification import read_glottolog
from website.apps.core.models import Language, Location


class Command(BaseCommand):
    help = 'Sets Location rows by glottocode from a glottolog-cldf checkout (dry run unless --apply)'

    def add_arguments(self, parser):
        parser.add_argument('cldf', help='glottolog-cldf "cldf" directory')
        parser.add_argument('--apply', action='store_true', help='save changes')

    def handle(self, *args, **options):
        glottolog, _ = read_glottolog(options['cldf'])
        existing = {loc.glottocode: loc for loc in Location.objects.all()}
        changes, missing = [], []
        gcs = Language.objects.exclude(glottocode=None).exclude(glottocode='').values_list('glottocode', flat=True)
        for gc in sorted(set(gcs)):
            row = glottolog.get(gc)
            if not row or not row['Latitude']:
                missing.append(gc)
                continue
            lat, lng = float(row['Latitude']), float(row['Longitude'])
            loc = existing.get(gc)
            if not loc or (loc.latitude, loc.longitude) != (lat, lng):
                changes.append((loc or Location(glottocode=gc), lat, lng))

        for loc, lat, lng in changes:
            old = f'{loc.latitude}, {loc.longitude}' if loc.pk else 'new'
            self.stdout.write(f'{loc.glottocode}\t{old} -> {lat}, {lng}')
        self.stdout.write(f'\nNo Glottolog coordinates ({len(missing)}): ' + ' '.join(missing))
        self.stdout.write(f'\n{len(changes)} changes' + ('' if options['apply'] else ' (dry run, use --apply)'))

        if options['apply']:
            editor = User.objects.filter(is_superuser=True).order_by('pk').first()
            if editor is None:
                raise CommandError('Need a superuser as editor for new locations')
            with transaction.atomic(), reversion.create_revision():
                reversion.set_comment(f'sync_locations from {options["cldf"]}')
                for loc, lat, lng in changes:
                    loc.latitude, loc.longitude = lat, lng
                    if not loc.pk:
                        loc.editor = editor
                    loc.save()
