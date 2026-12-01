from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from wagtail.blocks.field_block import FieldBlockAdapter

from wagtailgeowidget.blocks import GoogleMapsBlock, LeafletBlock

MAP_BLOCKS = (GoogleMapsBlock, LeafletBlock)


def get_admin_meta(block):
    return FieldBlockAdapter().js_args(block)[2]


class MapBlockRequiredTestCase(SimpleTestCase):
    def test_empty_value_is_rejected_by_default(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                with self.assertRaises(ValidationError):
                    block_class().clean("")

    def test_optional_block_saves_and_loads_empty_value(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                block = block_class(required=False)
                stored = block.get_prep_value(block.clean(""))
                self.assertIsNone(block.to_python(stored))

    def test_draft_with_empty_required_block_can_be_loaded(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                block = block_class()
                block.defer_required_validation()
                stored = block.get_prep_value(block.clean(""))
                self.assertIsNone(block.to_python(stored))

    def test_admin_shows_optional_block_as_not_required(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                self.assertTrue(get_admin_meta(block_class())["required"])
                self.assertFalse(
                    get_admin_meta(block_class(required=False))["required"]
                )


class MapBlockHelpTextTestCase(SimpleTestCase):
    def test_help_text_is_shown_in_admin(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                block = block_class(help_text="Drag the marker to the entrance")
                self.assertEqual(
                    get_admin_meta(block)["helpText"], "Drag the marker to the entrance"
                )


class MapBlockValueTestCase(SimpleTestCase):
    def test_invalid_value_raises_error_naming_the_value(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                with self.assertRaisesMessage(ValueError, "'not a location'"):
                    block_class().to_python("not a location")

    def test_location_string_is_parsed_into_lat_lng(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                self.assertEqual(
                    block_class().to_python("SRID=4326;POINT(18.06858 59.329)"),
                    {"lat": "59.329", "lng": "18.06858", "srid": "4326"},
                )

    def test_location_stored_with_exponents_can_be_loaded(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                self.assertEqual(
                    block_class().to_python("SRID=4326;POINT(18.06858 1e-7)"),
                    {"lat": "1e-7", "lng": "18.06858", "srid": "4326"},
                )

    def test_stored_location_is_sent_to_admin_as_location_string(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                block = block_class()
                stored = {"lat": "59.329", "lng": "18.06858", "srid": "4326"}
                self.assertEqual(
                    block.get_form_state(block.to_python(stored)),
                    "SRID=4326;POINT(18.06858 59.329)",
                )
