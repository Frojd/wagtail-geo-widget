import html
import json
import re

from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from django.test import TestCase
from wagtail.admin.panels import ObjectList

from tests.geopage.models import (
    ClassicGeoPageWithLeaflet,
    ClassicGeoPageWithLeafletAndZoom,
    ClassicGeoPageWithZoom,
    GeoPage,
)
from wagtailgeowidget import geocoders
from wagtailgeowidget.panels import GoogleMapsPanel, LeafletPanel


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


class SwerefLocation(models.Model):
    location = models.PointField(srid=3006, null=True, blank=True)

    class Meta:
        app_label = "tests"


MAP_PANELS = (
    (GoogleMapsPanel, "google-maps-field"),
    (LeafletPanel, "leaflet-field"),
)


def sweref_form(panel_class, data=None, instance=None):
    edit_handler = ObjectList([panel_class("location")]).bind_to_model(SwerefLocation)
    return edit_handler.get_form_class()(
        data=data, instance=instance or SwerefLocation()
    )


class ProjectedPointFieldTestCase(TestCase):
    def test_stored_point_is_shown_at_its_lat_lng(self):
        stored = Point(18.06858, 59.329, srid=4326).transform(3006, clone=True)

        for panel_class, controller in MAP_PANELS:
            with self.subTest(panel_class.__name__):
                form = sweref_form(
                    panel_class, instance=SwerefLocation(location=stored)
                )
                location = widget_options(form["location"], controller)[
                    "defaultLocation"
                ]

                self.assertAlmostEqual(location["lat"], 59.329, places=5)
                self.assertAlmostEqual(location["lng"], 18.06858, places=5)

    def test_location_posted_by_the_map_is_saved_at_the_same_place(self):
        for panel_class, controller in MAP_PANELS:
            with self.subTest(panel_class.__name__):
                srid = widget_options(sweref_form(panel_class)["location"], controller)[
                    "srid"
                ]
                posted = "SRID={};POINT({} {})".format(srid, 18.06858, 59.329)

                form = sweref_form(panel_class, data={"location": posted})
                self.assertTrue(form.is_valid(), form.errors)

                saved = form.cleaned_data["location"]
                self.assertEqual(saved.srid, 3006)
                saved.transform(4326)
                self.assertAlmostEqual(saved.y, 59.329, places=5)
                self.assertAlmostEqual(saved.x, 18.06858, places=5)
