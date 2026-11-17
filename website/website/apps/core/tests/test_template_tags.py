from django.test import SimpleTestCase, TestCase
from django.contrib.auth.models import User
from website.apps.core.templatetags.website_tags import link_ethnologue
from website.apps.core.templatetags.website_tags import link_olac
from website.apps.core.templatetags.website_tags import link_glottolog
from website.apps.core.templatetags.website_tags import link_wikipedia
from website.apps.core.models import Language

class LanguageMixin:
    """
    Mixin for testing the various linking functions
    
    This will test if they handle empty/null values gracefully, and return the
    expected URL for a given isocode
    """
    function = None # Override in child functions
    expected = None # Override in child functions
    
    @classmethod
    def setUpTestData(cls):
        cls.editor = User.objects.create(username='admin')
        cls.language = Language.objects.create(
            language='A', slug='langa', 
            information='i.1', classification='a, b',
            isocode='aaa', glottocode='aaaa1234',
            editor=cls.editor
        )
    
    def test_empty(self):
        self.assertEqual(self.function(""), "")
        
    def test_null(self):
        self.assertEqual(self.function(None), "")
    
    def test_expected(self):
        f = self.function(self.language).strip()
        self.assertEqual(f, self.expected)
        

class Test_Link_Ethnologue(LanguageMixin, TestCase):
    function = staticmethod(link_ethnologue)
    expected = "http://www.ethnologue.com/language/aaa"


class Test_Link_Olac(LanguageMixin, TestCase):
    function = staticmethod(link_olac)
    expected = "https://www.language-archives.org/language/aaa"


class Test_Link_Glottolog(LanguageMixin, TestCase):
    function = staticmethod(link_glottolog)
    expected = "http://glottolog.org/resource/languoid/id/aaaa1234"


class Test_Link_Wikipedia(LanguageMixin, TestCase):
    function = staticmethod(link_wikipedia)
    expected = "https://en.wikipedia.org/wiki/ISO_639:aaa"



class Test_IfInstalledSyntax(TestCase):
    def test_bad_arguments_raise_template_syntax_error(self):
        from django.template import Template, TemplateSyntaxError
        with self.assertRaises(TemplateSyntaxError):
            Template('{% load website_tags %}{% ifinstalled %}x{% endifinstalled %}')


class Test_ElidedPages(SimpleTestCase):
    def test_elides_long_ranges(self):
        from django.core.paginator import Paginator
        from website.apps.core.templatetags.website_tags import elided_pages
        page = Paginator(range(1000), 10).page(50)
        self.assertEqual(list(elided_pages(page)), [1, '…', 48, 49, 50, 51, 52, '…', 100])
