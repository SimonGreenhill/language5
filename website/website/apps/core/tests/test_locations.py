import csv
import tempfile
from io import StringIO
from pathlib import Path

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from website.apps.core.models import Language, Location, locations_for


class TestLocationsFor(TestCase):
    @classmethod
    def setUpTestData(cls):
        ed = cls.ed = User.objects.create_superuser('admin', 'a@b.c', 'x')
        cls.gc_only = Language.objects.create(language='B', slug='b', glottocode='bbbb1234', editor=ed)
        cls.both = Language.objects.create(language='C', slug='c', isocode='ccc', glottocode='cccc1234', editor=ed)
        cls.iso_only = Language.objects.create(language='A', slug='a', isocode='aaa', editor=ed)
        cls.no_loc = Language.objects.create(language='D', slug='d', glottocode='dddd1234', editor=ed)
        cls.loc_b = Location.objects.create(glottocode='bbbb1234', latitude=2, longitude=2, editor=ed)
        cls.loc_c = Location.objects.create(glottocode='cccc1234', latitude=4, longitude=4, editor=ed)

    def test_lookup(self):
        locs = locations_for([self.iso_only, self.gc_only, self.both, self.no_loc])
        self.assertEqual(locs, {self.gc_only.pk: self.loc_b, self.both.pk: self.loc_c})

    def test_language_page_without_isocode_has_map(self):
        response = self.client.get(self.gc_only.get_absolute_url())
        self.assertEqual(response.context['location'], self.loc_b)
        self.assertNotContains(response, 'No location stored')

    def test_sync_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            with open(d / 'languages.csv', 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['ID', 'Name', 'Level', 'Language_ID', 'Latitude', 'Longitude'])
                w.writerow(['bbbb1234', 'B', 'language', '', '-5.5', '145.25'])  # moved
                w.writerow(['cccc1234', 'C', 'language', '', '4', '4'])  # unchanged
                w.writerow(['dddd1234', 'D', 'language', '', '', ''])  # no coordinates
                w.writerow(['eeee1234', 'E', 'language', '', '-6', '146'])  # new
            with open(d / 'values.csv', 'w', newline='') as f:
                csv.writer(f).writerow(['ID', 'Language_ID', 'Parameter_ID', 'Value'])
            Language.objects.create(language='E', slug='e', glottocode='eeee1234', editor=self.ed)

            call_command('sync_locations', tmp, stdout=StringIO())
            self.assertEqual(Location.objects.count(), 2)  # dry run

            out = StringIO()
            call_command('sync_locations', tmp, '--apply', stdout=out)
        self.assertIn('2 changes', out.getvalue())
        self.assertEqual(Location.objects.get(glottocode='bbbb1234').latitude, -5.5)
        self.assertEqual(Location.objects.get(glottocode='eeee1234').latitude, -6)
        self.assertIn('No Glottolog coordinates (1): dddd1234', out.getvalue())
