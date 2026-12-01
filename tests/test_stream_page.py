from django.test import TestCase
from wagtail.models import Page
from wagtail.test.utils.form_data import nested_form_data, streamfield

from tests.geopage.models import GeoStreamPage

STOCKHOLM = "SRID=4326;POINT(18.06858 59.329)"
GOTHENBURG = "SRID=4326;POINT(11.97456 57.70887)"


class GeoStreamPageRoundTripTestCase(TestCase):
    def save_page_from_form(self, body):
        field = GeoStreamPage._meta.get_field("body").formfield()
        data = nested_form_data({"body": streamfield(body)})
        page = GeoStreamPage(
            title="Map page",
            body=field.clean(field.widget.value_from_datadict(data, {}, "body")),
        )
        Page.get_first_root_node().add_child(instance=page)
        return GeoStreamPage.objects.get(pk=page.pk)

    def test_map_locations_survive_save_and_reload(self):
        page = self.save_page_from_form(
            [
                ("map", STOCKHOLM),
                ("map_with_leaflet", GOTHENBURG),
                ("map_struct", {"address": "Drottninggatan 1", "map": STOCKHOLM}),
            ]
        )

        self.assertEqual(
            page.body[0].value, {"lat": "59.329", "lng": "18.06858", "srid": "4326"}
        )
        self.assertEqual(
            page.body[1].value,
            {"lat": "57.70887", "lng": "11.97456", "srid": "4326"},
        )
        self.assertEqual(page.body[2].value["address"], "Drottninggatan 1")
        self.assertEqual(
            page.body[2].value["map"],
            {"lat": "59.329", "lng": "18.06858", "srid": "4326"},
        )

    def test_reloaded_locations_are_sent_back_to_the_edit_form(self):
        page = self.save_page_from_form(
            [
                ("map", STOCKHOLM),
                ("map_with_leaflet", GOTHENBURG),
                ("map_struct", {"address": "Drottninggatan 1", "map": STOCKHOLM}),
            ]
        )

        stream_block = GeoStreamPage._meta.get_field("body").stream_block
        form_values = [
            child["value"] for child in stream_block.get_form_state(page.body)
        ]

        self.assertEqual(form_values[0], STOCKHOLM)
        self.assertEqual(form_values[1], GOTHENBURG)
        self.assertEqual(form_values[2]["map"], STOCKHOLM)
