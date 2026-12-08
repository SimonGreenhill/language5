from django.views.generic import DetailView, ListView
from django.urls import reverse
from website.apps.core.models import Language, locations_for
from website.apps.lexicon.models import Word, CognateSet


def prepare_map_data(queryset):
    """Map records for lexicon entries whose language has a location"""
    entries = list(queryset)
    locations = locations_for({e.language for e in entries})
    return [
        {
            'label': e.entry,
            'language': e.language,
            'isocode': e.language.isocode,
            'url': reverse('language-detail', kwargs={'language': e.language.slug}),
            'latitude': locations[e.language_id].latitude,
            'longitude': locations[e.language_id].longitude,
        }
        for e in entries if e.language_id in locations
    ]


class LanguageMap(ListView):
    """Word Map Detail"""
    model = Language
    template_name = 'maps/language.html'


class DataMap(ListView):
    """Data Quantity Visualisation Detail"""
    model = Language
    template_name = 'maps/data.html'


class WordMap(DetailView):
    """Word Map Detail"""
    model = Word
    template_name = 'maps/word.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['records'] = prepare_map_data(
            kwargs['object'].lexicon_set.select_related('language').all()
        )
        return context


class CognateSetMap(DetailView):
    """Cognate Set Detail"""
    model = CognateSet
    template_name = 'maps/cognateset.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        records = kwargs['object'].cognate_set.all()
        records = records.select_related('lexicon__language').all()
        context['records'] = prepare_map_data([
            _.lexicon for _ in records
        ])
        return context

