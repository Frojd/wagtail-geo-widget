import html
import json
import re
from unittest import mock

from django import forms
from django.contrib.gis import forms as gis_forms
from django.test import SimpleTestCase, TestCase

from wagtailgeowidget import app_settings, geocoders
from wagtailgeowidget.blocks import GeoAddressBlock
from wagtailgeowidget.widgets import (
    GeocoderField,
    GeocoderFieldAdapter,
    GoogleMapsField,
    GoogleMapsFieldAdapter,
    LeafletField,
    LeafletFieldAdapter,
)

MAP_WIDGETS = (
    (GoogleMapsField, "google-maps-field"),
    (LeafletField, "leaflet-field"),
)


def read_widget_options(rendered, controller):
    match = re.search(r'data-{}-options-value="([^"]*)"'.format(controller), rendered)
    return json.loads(html.unescape(match.group(1)))


def get_test_api_key():
    return "key-from-dotted-path"


class GoogleMapsFieldTestCase(TestCase):
    def test_google_maps_field_contains_construct(self):
        widget = GoogleMapsField()
        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )

        self.assertIn(
            '<input type="hidden" name="field" id="X" data-controller="google-maps-field"',
            html,
        )

    def test_streamfield_widget_uses_empty_id_prefix(self):
        """Test that StreamField widgets use empty id_prefix."""

        widget = GoogleMapsField(srid=4326, id_prefix="")

        self.assertEqual(widget.id_prefix, "")

    def test_fieldpanel_widget_includes_stimulus_attributes(self):
        """Test that FieldPanel widgets (id_prefix='id_') include Stimulus controller attributes."""

        widget = GoogleMapsField(srid=4326, id_prefix="id_")
        html = widget.render(
            "field",
            "SRID=4326;POINT(18.0686 59.3293)",
            {
                "id": "test-field",
            },
        )

        self.assertIn('data-controller="google-maps-field"', html)
        self.assertIn("data-google-maps-field-options-value=", html)

    def test_streamfield_widget_excludes_stimulus_attributes(self):
        """Test that StreamField widgets (id_prefix='') exclude Stimulus controller attributes."""
        widget = GoogleMapsField(srid=4326, id_prefix="")

        html = widget.render(
            "field",
            "SRID=4326;POINT(18.0686 59.3293)",
            {
                "id": "test-field",
            },
        )

        self.assertNotIn('data-controller="google-maps-field"', html)
        self.assertNotIn("data-google-maps-field-options-value=", html)

    def test_telepath_adapter_js_args_structure(self):
        """Test that the adapter returns correct js_args structure for Telepath."""

        widget = GoogleMapsField(
            srid=4326,
            address_field="address",
            zoom_field="zoom",
        )
        adapter = GoogleMapsFieldAdapter()

        result = adapter.js_args(widget)

        self.assertEqual(len(result), 2)

        self.assertIsInstance(result[0], str)
        self.assertIn('<input type="hidden"', result[0])

        self.assertIsInstance(result[1], dict)
        options = result[1]

        self.assertIn("srid", options)
        self.assertIn("addressField", options)
        self.assertIn("zoomField", options)
        self.assertIn("defaultLocation", options)
        self.assertIn("zoom", options)
        self.assertIn("mapId", options)

        self.assertEqual(options["srid"], 4326)
        self.assertEqual(options["addressField"], "address")
        self.assertEqual(options["zoomField"], "zoom")

    def test_telepath_adapter_streamfield_excludes_stimulus_attributes(self):
        """Test that HTML by adapter for StreamField widget has no Stimulus attributes."""

        widget = GoogleMapsField(srid=4326, id_prefix="")
        adapter = GoogleMapsFieldAdapter()

        result = adapter.js_args(widget)
        html = result[0]

        self.assertNotIn("data-controller=", html)
        self.assertNotIn("data-google-maps-field-options-value=", html)


class LeafletFieldTestCase(TestCase):
    def test_leaflet_field_contains_construct(self):
        widget = LeafletField()
        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )

        self.assertIn(
            '<input type="hidden" name="field" id="X" data-controller="leaflet-field"',
            html,
        )

    def test_value_are_parsed_properly(self):
        widget = LeafletField()

        from html import escape

        html = widget.render(
            "field",
            "SRID=5432;POINT(12.0 13.0)",
            {
                "id": "X",
            },
        )
        self.assertIn(escape('"lat": "13.0"'), html)
        self.assertIn(escape('"lng": "12.0"'), html)

    def test_streamfield_widget_uses_empty_id_prefix(self):
        """Test that StreamField widgets use empty id_prefix."""

        widget = LeafletField(srid=4326, id_prefix="")

        self.assertEqual(widget.id_prefix, "")

    def test_fieldpanel_widget_includes_stimulus_attributes(self):
        """Test that FieldPanel widgets (id_prefix='id_') include Stimulus controller attributes."""

        widget = LeafletField(srid=4326, id_prefix="id_")
        html = widget.render(
            "field",
            "SRID=4326;POINT(18.0686 59.3293)",
            {
                "id": "test-field",
            },
        )

        self.assertIn('data-controller="leaflet-field"', html)
        self.assertIn("data-leaflet-field-options-value=", html)

    def test_streamfield_widget_excludes_stimulus_attributes(self):
        """Test that StreamField widgets (id_prefix='') exclude Stimulus controller attributes."""

        widget = LeafletField(srid=4326, id_prefix="")

        html = widget.render(
            "field",
            "SRID=4326;POINT(18.0686 59.3293)",
            {
                "id": "test-field",
            },
        )

        self.assertNotIn('data-controller="leaflet-field"', html)
        self.assertNotIn("data-leaflet-field-options-value=", html)

    def test_telepath_adapter_js_args_structure(self):
        """Test that the adapter returns correct js_args structure for Telepath."""

        widget = LeafletField(
            srid=4326,
            address_field="address",
            zoom_field="zoom",
        )
        adapter = LeafletFieldAdapter()

        result = adapter.js_args(widget)

        self.assertEqual(len(result), 2)

        self.assertIsInstance(result[0], str)
        self.assertIn('<input type="hidden"', result[0])

        self.assertIsInstance(result[1], dict)
        options = result[1]

        self.assertIn("srid", options)
        self.assertIn("addressField", options)
        self.assertIn("zoomField", options)
        self.assertIn("defaultLocation", options)
        self.assertIn("zoom", options)

        self.assertEqual(options["srid"], 4326)
        self.assertEqual(options["addressField"], "address")
        self.assertEqual(options["zoomField"], "zoom")

    def test_telepath_adapter_streamfield_excludes_stimulus_attributes(self):
        """Test that HTML by adapter for StreamField widget has no Stimulus attributes."""

        widget = LeafletField(srid=4326, id_prefix="")
        adapter = LeafletFieldAdapter()

        result = adapter.js_args(widget)
        html = result[0]

        self.assertNotIn("data-controller=", html)
        self.assertNotIn("data-leaflet-field-options-value=", html)


class GeocoderFieldTestCase(TestCase):
    def setUp(self):
        app_settings.MAPBOX_ACCESS_TOKEN = None
        app_settings.MAPBOX_LANGUAGE = "en"

    def test_geocoder_field_contains_construct(self):
        widget = GeocoderField()
        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )

        self.assertIn(
            '<input type="text" name="field" id="X" data-controller="geocoder-field" data-geocoder-field-geocoder-value="nominatim"',
            html,
        )

    def test_googlemaps_geocoder_returns_googlemaps_field(self):
        widget = GeocoderField(geocoder=geocoders.GOOGLE_MAPS)

        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )
        self.assertIn(
            '<input type="text" name="field" id="X" data-controller="geocoder-field" data-geocoder-field-geocoder-value="google_maps"',
            html,
        )

    def test_googlemaps_places_geocoder_returns_googlemaps_field(self):
        widget = GeocoderField(geocoder=geocoders.GOOGLE_MAPS_PLACES)

        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )
        self.assertIn(
            '<input type="text" name="field" id="X" data-controller="geocoder-field" data-geocoder-field-geocoder-value="google_maps_places"',
            html,
        )

    def test_googlemaps_places_new_geocoder_returns_googlemaps_field(self):
        widget = GeocoderField(geocoder=geocoders.GOOGLE_MAPS_PLACES_NEW)

        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )
        self.assertIn(
            '<input type="text" name="field" id="X" data-controller="geocoder-field" data-geocoder-field-geocoder-value="google_maps_places_new"',
            html,
        )

    def test_mapbox_geocoder_returns_googlemaps_field(self):
        widget = GeocoderField(geocoder=geocoders.MAPBOX)

        from html import escape

        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )
        self.assertIn(
            '<input type="text" name="field" id="X" data-controller="geocoder-field" data-geocoder-field-geocoder-value="mapbox"',
            html,
        )
        self.assertIn(escape('accessToken": null'), html)

    def test_mapbox_access_token_gets_outputted(self):
        app_settings.MAPBOX_ACCESS_TOKEN = "<MAPBOX ACCESS TOKEN>"

        widget = GeocoderField(geocoder=geocoders.MAPBOX)

        from html import escape

        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )
        self.assertIn(
            '<input type="text" name="field" id="X" data-controller="geocoder-field" data-geocoder-field-geocoder-value="mapbox"',
            html,
        )
        self.assertIn(escape('accessToken": "<MAPBOX ACCESS TOKEN>'), html)

        app_settings.MAPBOX_ACCESS_TOKEN = None

    def test_mapbox_language_parameter_gets_outputted(self):
        widget = GeocoderField(geocoder=geocoders.MAPBOX)

        from html import escape

        html = widget.render(
            "field",
            "",
            {
                "id": "X",
            },
        )
        self.assertIn(
            '<input type="text" name="field" id="X" data-controller="geocoder-field" data-geocoder-field-geocoder-value="mapbox"',
            html,
        )
        self.assertIn(escape('language": "en'), html)


class MapWidgetTestCase(SimpleTestCase):
    def test_widget_in_a_plain_form_saves_the_posted_location(self):
        for widget_class, controller in MAP_WIDGETS:
            with self.subTest(widget_class.__name__):

                class LocationForm(forms.Form):
                    location = gis_forms.PointField(srid=4326, widget=widget_class())

                srid = read_widget_options(str(LocationForm()["location"]), controller)[
                    "srid"
                ]
                posted = "SRID={};POINT({} {})".format(srid, 18.06858, 59.329)

                form = LocationForm(data={"location": posted})
                self.assertTrue(form.is_valid(), form.errors)
                self.assertAlmostEqual(form.cleaned_data["location"].y, 59.329)
                self.assertAlmostEqual(form.cleaned_data["location"].x, 18.06858)

    def test_unparseable_value_falls_back_to_default_location(self):
        for widget_class, controller in MAP_WIDGETS:
            with self.subTest(widget_class.__name__):
                rendered = widget_class().render(
                    "location", "not a location", {"id": "id_location"}
                )

                self.assertEqual(
                    read_widget_options(rendered, controller)["defaultLocation"],
                    app_settings.GEO_WIDGET_DEFAULT_LOCATION,
                )

    def test_render_without_id_raises(self):
        for widget in (GoogleMapsField(), LeafletField(), GeocoderField()):
            with self.subTest(type(widget).__name__):
                with self.assertRaises(TypeError):
                    widget.render("location", "", {})


@mock.patch.object(app_settings, "GOOGLE_MAPS_V3_APIKEY", "key-from-setting")
class GoogleMapsScriptTestCase(SimpleTestCase):
    def test_api_key_setting_is_used(self):
        with mock.patch.object(app_settings, "GOOGLE_MAPS_V3_APIKEY_CALLBACK", None):
            self.assertIn("key=key-from-setting", str(GoogleMapsField().media))

    def test_api_key_callback_overrides_setting(self):
        with mock.patch.object(
            app_settings, "GOOGLE_MAPS_V3_APIKEY_CALLBACK", lambda: "key-from-callable"
        ):
            self.assertIn("key=key-from-callable", str(GoogleMapsField().media))

    def test_api_key_callback_as_dotted_path(self):
        with mock.patch.object(
            app_settings,
            "GOOGLE_MAPS_V3_APIKEY_CALLBACK",
            "tests.test_widgets.get_test_api_key",
        ):
            self.assertIn("key=key-from-dotted-path", str(GoogleMapsField().media))

    def test_google_maps_geocoder_loads_the_maps_script(self):
        self.assertIn(
            "maps.google.com",
            str(GeocoderField(geocoder=geocoders.GOOGLE_MAPS).media),
        )
        self.assertNotIn(
            "maps.google.com",
            str(GeocoderField(geocoder=geocoders.NOMINATIM).media),
        )


class GeocoderFieldAdapterTestCase(SimpleTestCase):
    @mock.patch.object(app_settings, "MAPBOX_ACCESS_TOKEN", "mapbox-token")
    @mock.patch.object(app_settings, "MAPBOX_LANGUAGE", "sv")
    def test_streamfield_geocoder_gets_the_same_params_as_panels(self):
        for geocoder in (geocoders.MAPBOX, geocoders.NOMINATIM):
            with self.subTest(geocoder):
                widget = GeocoderField(geocoder=geocoder)
                rendered = widget.render("address", "", {"id": "id_address"})
                panel_params = read_widget_options(rendered, "geocoder-field")["params"]
                streamfield_params = GeocoderFieldAdapter().js_args(widget)[-1]

                self.assertEqual(streamfield_params, panel_params)

    @mock.patch.object(app_settings, "MAPBOX_ACCESS_TOKEN", "mapbox-token")
    @mock.patch.object(app_settings, "MAPBOX_LANGUAGE", "sv")
    def test_streamfield_mapbox_geocoder_gets_token_and_language(self):
        widget = GeocoderField(geocoder=geocoders.MAPBOX)

        self.assertEqual(
            GeocoderFieldAdapter().js_args(widget)[-1],
            {"accessToken": "mapbox-token", "language": "sv"},
        )

    def test_streamfield_address_block_is_only_set_up_by_telepath(self):
        html = GeocoderFieldAdapter().js_args(
            GeoAddressBlock(geocoder=geocoders.MAPBOX).field.widget
        )[0]

        self.assertNotIn("data-controller=", html)
        self.assertIn(
            'data-geocoder-field-geocoder-value="{}"'.format(geocoders.MAPBOX), html
        )
