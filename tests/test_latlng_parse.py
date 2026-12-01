from typing import Dict, cast

from django.test import SimpleTestCase

from wagtailgeowidget.helpers import geosgeometry_str_to_struct


class LatLngParseTestCase(SimpleTestCase):
    def test_that_basic_parsing_works(self):
        struct = geosgeometry_str_to_struct("SRID=5432;POINT(12.0 13.0)")
        struct = cast(Dict, struct)

        self.assertEqual(struct["srid"], "5432")
        self.assertEqual(struct["x"], "12.0")
        self.assertEqual(struct["y"], "13.0")

    def test_none_is_returned_on_invalid_struct(self):
        struct = geosgeometry_str_to_struct("S=5432_P(12.0 13.0)")

        self.assertEqual(struct, None)

    def test_that_optional_space_between_point_and_data_is_accepted(self):
        struct = geosgeometry_str_to_struct("SRID=5432;POINT (12.0 13.0)")
        struct = cast(Dict, struct)

        self.assertEqual(struct["srid"], "5432")
        self.assertEqual(struct["x"], "12.0")
        self.assertEqual(struct["y"], "13.0")

    def test_negative_coords(self):
        struct = geosgeometry_str_to_struct("SRID=5432;POINT(12.0 -13.0)")
        struct = cast(Dict, struct)

        self.assertEqual(struct["srid"], "5432")
        self.assertEqual(struct["x"], "12.0")
        self.assertEqual(struct["y"], "-13.0")

    def test_coords_with_exponents(self):
        struct = geosgeometry_str_to_struct("SRID=4326;POINT(1e-7 -1.2345E-7)")
        struct = cast(Dict, struct)

        self.assertEqual(struct["x"], "1e-7")
        self.assertEqual(struct["y"], "-1.2345E-7")
