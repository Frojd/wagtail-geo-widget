import html
import json
import re

from django.contrib.gis.geos import Point
from django.test import TestCase

from tests.geopage.models import (
    ClassicGeoPageWithLeaflet,
    ClassicGeoPageWithLeafletAndZoom,
    ClassicGeoPageWithZoom,
    GeoPage,
)
from wagtailgeowidget import geocoders


def edit_form(page):
    form_class = type(page).get_edit_handler().get_form_class()
    return form_class(instance=page)


def widget_options(bound_field, controller):
    rendered = str(bound_field)
    match = re.search(r'data-{}-options-value="([^"]*)"'.format(controller), rendered)
    return json.loads(html.unescape(match.group(1)))


def geocoder_of(bound_field):
    match = re.search(r'data-geocoder-field-geocoder-value="([^"]*)"', str(bound_field))
    return match.group(1)


class GoogleMapsPanelTestCase(TestCase):
    def test_panel_options_reach_the_edit_form(self):
        location = edit_form(ClassicGeoPageWithZoom())["location"]
        options = widget_options(location, "google-maps-field")

        self.assertEqual(options["addressField"], "address")
        self.assertEqual(options["zoomField"], "zoom")
        self.assertIn("google-maps-field-location--hide", str(location))

    def test_saved_point_is_shown_on_the_map(self):
        page = GeoPage(location=Point(18.06858, 59.329, srid=4326))
        options = widget_options(edit_form(page)["location"], "google-maps-field")

        self.assertEqual(options["defaultLocation"], {"lat": 59.329, "lng": 18.06858})


class LeafletPanelTestCase(TestCase):
    def test_panel_options_reach_the_edit_form(self):
        location = edit_form(ClassicGeoPageWithLeafletAndZoom())["location"]
        options = widget_options(location, "leaflet-field")

        self.assertEqual(options["addressField"], "address")
        self.assertEqual(options["zoomField"], "zoom")
        self.assertIn("leaflet-field-location--hide", str(location))

    def test_saved_location_string_is_shown_on_the_map(self):
        page = ClassicGeoPageWithLeaflet(location="SRID=4326;POINT(18.06858 59.329)")
        options = widget_options(edit_form(page)["location"], "leaflet-field")

        self.assertEqual(
            options["defaultLocation"], {"lat": "59.329", "lng": "18.06858"}
        )


class GeoAddressPanelTestCase(TestCase):
    def test_geocoder_reaches_the_edit_form(self):
        self.assertEqual(
            geocoder_of(edit_form(ClassicGeoPageWithZoom())["address"]),
            geocoders.GOOGLE_MAPS,
        )
        self.assertEqual(
            geocoder_of(edit_form(ClassicGeoPageWithLeaflet())["address"]),
            geocoders.MAPBOX,
        )
