from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from wagtail.blocks.field_block import FieldBlockAdapter

from wagtailgeowidget.blocks import GoogleMapsBlock, LeafletBlock

MAP_BLOCKS = (GoogleMapsBlock, LeafletBlock)


def admin_meta(block):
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
                self.assertTrue(admin_meta(block_class())["required"])
                self.assertFalse(admin_meta(block_class(required=False))["required"])


class MapBlockHelpTextTestCase(SimpleTestCase):
    def test_help_text_is_shown_in_admin(self):
        for block_class in MAP_BLOCKS:
            with self.subTest(block_class.__name__):
                block = block_class(help_text="Drag the marker to the entrance")
                self.assertEqual(
                    admin_meta(block)["helpText"], "Drag the marker to the entrance"
                )
