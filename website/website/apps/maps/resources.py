from django.db.models import Count
from django.urls import reverse

from tastypie import fields
from tastypie.resources import Resource
from tastypie.cache import SimpleCache

from website.apps.core.models import Language, locations_for


class MapObj:
    def __init__(self, adict):
        self.isocode = None
        self.language = None
        self.label = None
        self.longitude = None
        self.latitude = None
        self.url = None
        
        for k, v in adict.items():
            setattr(self, k, v)
        
        

class LanguageMapResource(Resource):
    label = fields.CharField(attribute='label')
    language = fields.CharField(attribute='language')
    isocode = fields.CharField(attribute='isocode', null=True)
    latitude = fields.FloatField(attribute='latitude')
    longitude = fields.FloatField(attribute='longitude')
    url = fields.CharField(attribute='url')
    count = fields.IntegerField(attribute='count')
    
    def determine_format(self, request):
        return 'application/json'
    
    class Meta:
        limit = 0  # show all
        max_limit = None  # else tastypie caps 'all' at 1000
        include_resource_uri = False
        allowed_methods = ['get']
        cache = SimpleCache(timeout=60 * 24, public=True)
        default_format = 'application/json'
    
    def obj_get_list(self, bundle, **kwargs):
        # Filtering disabled for brevity...
        return self.get_object_list(bundle.request)
        
    def get_object_list(self, request):
        langs = [L for L in Language.objects.annotate(count=Count('lexicon')).order_by('language', 'dialect') if L.count > 0]
        locations = locations_for(langs)
        return [
            MapObj({
                'isocode': L.isocode,
                'language': L.language,
                'label': L.language,
                'url': reverse('language-detail', kwargs={'language': L.slug}),
                'count': L.count,
                'latitude': locations[L.pk].latitude,
                'longitude': locations[L.pk].longitude,
            })
            for L in langs if L.pk in locations
        ]
