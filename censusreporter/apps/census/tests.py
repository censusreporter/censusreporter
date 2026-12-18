from unittest import mock

from django.test import TestCase
from .views import GeographyDetailView, SearchResultsView, ADDRESS_QUERY
from .profile import _filter_comparison_item_levels

class ParseTestCase(TestCase):
    def setUp(self):
        self.view = GeographyDetailView()

    def test_parse_typical(self):
        (geoid,slug) = self.view.parse_fragment('16000US1714000-chicago-il')
        self.assertEqual(geoid,'16000US1714000')
        self.assertEqual(slug,'chicago-il')

    def test_parse_geoid(self):
        (geoid,slug) = self.view.parse_fragment('16000US1714000')
        self.assertEqual(geoid,'16000US1714000')
        self.assertEqual(slug,None)

    def test_parse_census_geoid(self):
        (geoid,slug) = self.view.parse_fragment('1600000US1714000')
        self.assertEqual(geoid,'16000US1714000')
        self.assertEqual(slug,None)

    def test_parse_vermont(self):
        (geoid,slug) = self.view.parse_fragment('61000US50ADD-addison-state-senate-district-vt')
        self.assertEqual(geoid,'61000US50ADD')
        self.assertEqual(slug,'addison-state-senate-district-vt')

    def test_parse_problem_geoid(self):
        (geoid,slug) = self.view.parse_fragment('61000US50E-O')
        self.assertEqual(geoid,'61000US50E-O')
        self.assertEqual(slug,None)

    def test_parse_problem_geoid_and_slug(self):
        (geoid,slug) = self.view.parse_fragment('61000US50E-O-essex-orleans-state-senate-district-vt')
        self.assertEqual(geoid,'61000US50E-O')
        self.assertEqual(slug,'essex-orleans-state-senate-district-vt')


class SearchGeocodeTestCase(TestCase):
    def test_address_query(self):
        for q in ['300 Washington Ave N', '793 ho', '123A main', '123-45 Queens Blvd', 'N123W456 Main St', ' 1600 penn']:
            self.assertTrue(ADDRESS_QUERY.match(q), q)
        for q in ['55401', 'minneapolis', 'Springfield, IL', 'median income', 'B01001', '16000US2743000']:
            self.assertFalse(ADDRESS_QUERY.match(q), q)

    def _urls_requested(self, query):
        with mock.patch('census.views.r_session') as session:
            session.get.return_value = mock.Mock(status_code=200, json=lambda: {'results': [], 'features': []})
            SearchResultsView().get_data(query)
        return [call.args[0] for call in session.get.call_args_list]

    def test_geocoder_called_for_address(self):
        urls = self._urls_requested('300 Washington Ave N')
        self.assertTrue(any('geocoder' in u for u in urls))

    def test_geocoder_not_called_for_other_text(self):
        for q in ['minneapolis', 'median income', '55401']:
            urls = self._urls_requested(q)
            self.assertEqual(len(urls), 1, q)
            self.assertFalse(any('geocoder' in u for u in urls), q)


class FilterTestCase(TestCase):
    def test_filter_comparison_item_levels_chicago(self):
        filtered = _filter_comparison_item_levels(CHICAGO_FILTER_TEST_DATA['parents'])
        self.assertEqual(len(filtered),5)
        self.assertEqual(filtered[0]['geoid'],"16000US1714000")
        self.assertEqual(filtered[1]['geoid'],"05000US17031")
        self.assertEqual(filtered[2]['geoid'],"31000US16980")
        self.assertEqual(filtered[3]['geoid'],"04000US17")
        self.assertEqual(filtered[4]['geoid'],"01000US")

    def test_filter_comparison_item_levels_tulsa(self):
        filtered = _filter_comparison_item_levels(TULSA_FILTER_TEST_DATA['parents'])
        self.assertEqual(len(filtered),5)
        self.assertEqual(filtered[0]['geoid'],"16000US4075000")
        self.assertEqual(filtered[1]['geoid'],"05000US40143")
        self.assertEqual(filtered[2]['geoid'],"31000US46140")
        self.assertEqual(filtered[3]['geoid'],"04000US40")
        self.assertEqual(filtered[4]['geoid'],"01000US")

CHICAGO_FILTER_TEST_DATA = {"parents": [
    {
    "coverage": 100,
    "display_name": "Chicago, IL",
    "geoid": "16000US1714000",
    "relation": "this",
    "sumlevel": "160"
    },
    {
    "coverage": 1.1341726,
    "display_name": "DuPage County, IL",
    "geoid": "05000US17043",
    "relation": "county",
    "sumlevel": "050"
    },
    {
    "coverage": 98.86583,
    "display_name": "Cook County, IL",
    "geoid": "05000US17031",
    "relation": "county",
    "sumlevel": "050"
    },
    {
    "coverage": 100,
    "display_name": "Chicago-Naperville-Elgin, IL-IN Metro Area",
    "geoid": "31000US16980",
    "relation": "CBSA",
    "sumlevel": "310"
    },
    {
    "coverage": 100,
    "display_name": "Illinois",
    "geoid": "04000US17",
    "relation": "state",
    "sumlevel": "040"
    },
    {
    "coverage": 100,
    "display_name": "United States",
    "geoid": "01000US",
    "relation": "nation",
    "sumlevel": "010"
    }
]}

TULSA_FILTER_TEST_DATA = {"parents": [
    {
    "coverage": 100,
    "display_name": "Tulsa, OK",
    "geoid": "16000US4075000",
    "relation": "this",
    "sumlevel": "160"
    },
    {
    "coverage": 0.066113375,
    "display_name": "Rogers County, OK",
    "geoid": "05000US40131",
    "relation": "county",
    "sumlevel": "050"
    },
    {
    "coverage": 5.3390484,
    "display_name": "Osage County, OK",
    "geoid": "05000US40113",
    "relation": "county",
    "sumlevel": "050"
    },
    {
    "coverage": 6.7297416,
    "display_name": "Wagoner County, OK",
    "geoid": "05000US40145",
    "relation": "county",
    "sumlevel": "050"
    },
    {
    "coverage": 87.8651,
    "display_name": "Tulsa County, OK",
    "geoid": "05000US40143",
    "relation": "county",
    "sumlevel": "050"
    },
    {
    "coverage": 100,
    "display_name": "Tulsa, OK Metro Area",
    "geoid": "31000US46140",
    "relation": "CBSA",
    "sumlevel": "310"
    },
    {
    "coverage": 100,
    "display_name": "Oklahoma",
    "geoid": "04000US40",
    "relation": "state",
    "sumlevel": "040"
    },
    {
    "coverage": 100,
    "display_name": "United States",
    "geoid": "01000US",
    "relation": "nation",
    "sumlevel": "010"
    }
]}
