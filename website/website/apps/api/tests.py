from django.test import TestCase

from website.apps.core.models import Location
from website.apps.lexicon.tests import DataMixin

# "language": {"list_endpoint": "/api/v1/language/",
# "languagemap": {"list_endpoint": "/api/v1/languagemap/", 
# "lexicon": {"list_endpoint": "/api/v1/lexicon/", 
# "source": {"list_endpoint": "/api/v1/source/", 
# "word": {"list_endpoint": "/api/v1/word/",

# TODO: test /api redirects to /api/v1


class Test_LanguageResource(DataMixin, TestCase):
    
    url = '/api/v1/language/'
    
    def setUp(self):
        self.response = self.client.get(self.url)
        self.json = self.response.json()
    
    def test_200ok(self):
        self.assertEqual(self.response.status_code, 200)
        
    def test_result(self):
        assert len(self.json['objects']) == 2
        records = [o['slug'] for o in self.json['objects']]
        assert 'langa' in records
        assert 'langb' in records
        
    def test_fields(self):
        expected = [
            'dialect', 'glottocode', 'added', 'language', 'classification', 'information',
            'slug', 'isocode', 'id'
        ]
        for o in self.json['objects']:
            for e in expected:
                assert e in o
    
    def test_fullname(self):
        assert self.json['objects'][0]['fullname'] == str(self.lang1)
        assert self.json['objects'][1]['fullname'] == str(self.lang2)
        


class Test_SourceResource(DataMixin, TestCase):

    url = '/api/v1/source/'
    
    def setUp(self):
        self.response = self.client.get(self.url)
        self.json = self.response.json()
    
    def test_200ok(self):
        self.assertEqual(self.response.status_code, 200)
        
    def test_result(self):
        assert len(self.json['objects']) == 2
        records = [o['slug'] for o in self.json['objects']]
        assert 'Jones2002' in records
        assert 'Smith1991' in records


class Test_WordResource(DataMixin, TestCase):

    url = '/api/v1/word/'
    
    def setUp(self):
        self.response = self.client.get(self.url)
        self.json = self.response.json()
    
    def test_200ok(self):
        self.assertEqual(self.response.status_code, 200)
        
    def test_result(self):
        assert len(self.json['objects']) == 3
        records = [o['slug'] for o in self.json['objects']]
        assert 'hand' in records
        assert 'one' in records
        assert 'two' in records
    
    def test_concepticon(self):
        expected = ['concepticon_gloss', 'concepticon_id']
        for o in self.json['objects']:
            for e in expected:
                assert e in o


class Test_LexiconResource(DataMixin, TestCase):
    
    url = '/api/v1/lexicon/'
    
    def setUp(self):
        self.response = self.client.get(self.url)
        self.json = self.response.json()
    
    def test_200ok(self):
        self.assertEqual(self.response.status_code, 200)
        
    def test_result(self):
        assert len(self.json['objects']) == 3
        records = [o['entry'] for o in self.json['objects']]
        assert 'A' in records
        assert 'B' in records
        assert 'C' in records

    def test_expected(self):
        expected = [
            'added', 'word', 'language', 'loan', 'annotation', 'source', 'source_gloss',
            'entry', 'id',
        ]
        for o in self.json['objects']:
            for e in expected:
                assert e in o

    def test_filter(self):
        response = self.client.get("%s?language=%d" % (self.url, self.lang1.id))
        records = [o['entry'] for o in response.json()['objects']]
        assert 'A' in records
        assert 'B' not in records
        assert 'C' in records

        response = self.client.get("%s?source=%d" % (self.url, self.source2.id))
        records = [o['entry'] for o in response.json()['objects']]
        assert 'A' not in records
        assert 'B' in records
        assert 'C' not in records



class Test_LanguageMapResource(DataMixin, TestCase):
    url = '/api/v1/languagemap/'
    
    def setUp(self):
        self.loc1 = Location.objects.create(
            glottocode=self.lang1.glottocode,
            latitude=1.0,
            longitude=-5.6,
            editor=self.editor
        )
        self.loc2 = Location.objects.create(
            glottocode=self.lang2.glottocode,
            latitude=-20.0,
            longitude=100.1,
            editor=self.editor
        )
        self.response = self.client.get(self.url)
        self.json = self.response.json()
    
    def test_200ok(self):
        self.assertEqual(self.response.status_code, 200)
        
    def test_result(self):
        assert len(self.json['objects']) == 2
        records = [o['language'] for o in self.json['objects']]
        assert 'A' in records
        assert 'B' in records


class Test_LexiconResourceQueries(DataMixin, TestCase):
    """Lexicon list must not issue queries per row (anonymous DoS vector)."""

    def count(self, url):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        with CaptureQueriesContext(connection) as q:
            self.assertEqual(self.client.get(url).status_code, 200)
        return len(q)

    def test_queries_do_not_scale_with_rows(self):
        from website.apps.lexicon.models import Lexicon
        before = self.count('/api/v1/lexicon/?limit=1000')
        for i in range(5):
            Lexicon.objects.create(
                language=self.lang1, word=self.word1, source=self.source1,
                editor=self.editor, entry='extra%d' % i
            )
        # different URL so tastypie's SimpleCache doesn't answer
        self.assertEqual(self.count('/api/v1/lexicon/?limit=999'), before)
