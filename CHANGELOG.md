# Changelog

## [Unreleased]
### Added
### Changed
### Fixed
- Install only the GDAL runtime in CI instead of libgdal-dev, cutting about 150 packages from every test job (@marteinn)

### Removed
### Security

## [10.0.0] - 2026.12.02
### Added
- Add support for Wagtail 7.4, 8.0 and 8.1 (@marteinn)
- Add support for Django 6.0 and 6.1 (@marteinn)
- Add support for Python 3.15 (@marteinn)
- Add Trivy security scan to CI (@marteinn)
- Add CI job that runs the test suite against the lowest declared dependency versions (@marteinn)
- Add frontend test suite with Vitest and jsdom (@marteinn)
- Run frontend tests in CI and keep npm dev dependencies updated with Dependabot (@marteinn)
- Add AGENTS.md stating that only non EOL versions of Wagtail, Django and Python are supported (@marteinn)
- Report test coverage in CI and fail the test job when it drops below 98 percent (@marteinn)
- Run Django system checks in CI for every Wagtail, Django and Python combination and fail on warnings (@marteinn)

### Changed
- Split CI into ci.yml and deploy.yml following Frojd standards, add zizmor workflow audit and concurrency control (@marteinn)
- Replace black and isort with ruff for formatting and linting (@marteinn)
- Move package metadata from setup.py to pyproject.toml, build with uv_build and lock dependencies and dev tools with uv (@marteinn)
- Publish to PyPI with trusted publishing and verify that the tag matches the built version (@marteinn)
- Set lower bounds on test dependencies (@marteinn)
- Update README screenshot (@marteinn)

### Fixed
- Address Trivy findings in dev Docker setup by running as non root user, using COPY instead of ADD and ignoring missing healthcheck (@marteinn)
- Install the Django version from the CI test matrix, it was previously ignored (@marteinn)
- Pin GitHub Actions to commit SHAs and replace psf/black action to comply with organization action policy (@marteinn)
- Pass required and help_text to the form field in GoogleMapsBlock and LeafletBlock, they were previously ignored (@marteinn)
- Return None instead of crashing when GoogleMapsBlock or LeafletBlock loads an empty value (@marteinn)
- Send Referer on OpenStreetMap tile and Nominatim requests so they are not blocked under the Django default same-origin referrer policy (@tomkins, @marteinn)
- Add django.contrib.postgres to example site dev settings so the dev Docker setup starts with Postgres on recent Wagtail versions (@marteinn)
- Raise ValueError naming the value when GoogleMapsBlock or LeafletBlock cannot parse a location, LeafletBlock previously failed with TypeError (@marteinn)
- Use tile.openstreetmap.org instead of the deprecated a b c subdomains for the default OpenStreetMap tile layer (@tomkins)
- Add tests for map block values saved and reloaded through a StreamField (@marteinn)
- Add tests for map panels in the page edit form (@marteinn)
- Fix map panels on a PointField with an SRID other than 4326 showing and saving locations at the wrong place (@marteinn)
- Default GoogleMapsField and LeafletField to SRID 4326 so they work in plain Django forms, they previously posted SRID null (@marteinn)
- Add tests for map widgets in plain forms, Google Maps script loading and geocoder options (@marteinn)
- Send MAPBOX_LANGUAGE to the Mapbox geocoder in StreamField blocks, it previously requested language undefined (@marteinn)
- Fix GeoAddressBlock in StreamField being initialized twice, which sent every geocode request twice (@marteinn)
- Add frontend tests for LeafletField marker, lat/lng, zoom and address field behaviour (@marteinn)
- Show the invalid location warning in LeafletField when the lat/lng field has no comma, it previously threw an error (@marteinn)
- Show the Google Maps error status in GoogleMapsField address lookup, errors were previously shown as not found or threw (@marteinn)
- Keep geocoder warnings visible when they follow a success message within 3 seconds and clear the message when the address is emptied (@marteinn)
- Save locations close to the equator or prime meridian without exponents and load locations already stored with exponents (@marteinn)
- Remove empty tests.py, admin.py and views.py placeholders from the example test apps (@marteinn)
- Show coordinates close to the equator or prime meridian without exponents in the lat/lng field (@marteinn)

### Removed
- Drop support for EOL Wagtail 6.3, 7.0, 7.1, 7.2 and 7.3 (@marteinn)
- Drop support for EOL Django 4.2 and 5.1 (@marteinn)
- Drop support for EOL Python 3.10 (@marteinn)
- Remove unused __build__ attribute from the package (@marteinn)
- Remove render_form from GoogleMapsBlock and LeafletBlock, it is no longer called by Wagtail and failed if called (@marteinn)
- Remove compatibility code for Wagtail versions before 7.1 from the telepath adapters and tests (@marteinn)

### Breaking changes
- Requires Python 3.11+, Wagtail 7.4+ and Django 5.2+
- GoogleMapsBlock and LeafletBlock now respect required=False and help_text, blocks declared with required=False are no longer required
- GoogleMapsBlock and LeafletBlock raise ValueError when a stored location cannot be parsed, previously Exception or TypeError
- GoogleMapsBlock.render_form and LeafletBlock.render_form are removed

## [9.1.0] - 2025.11.09
### Added
- Add support for Wagtail 7.2 (@marteinn)
- Add support for Python 3.14 (@marteinn)

### Fixed
- Fix double initialization bug in Wagtail 7.1+ causing streamfield map blocks not to read existing values ending up only showing default (@marteinn)
- Ignore CLAUDE.local.md config (@marteinn)

### Removed
- Drop support for EOL Python 3.9 (@marteinn)

## [9.0.0] - 2025.08.14
### Added
- Add support for Wagtail 7.1 (@marteinn)
- Add GOOGLE_MAPS_PLACES geocoder which uses the deprecated google.maps.places.Autocomplete widget (@marteinn)
- Add GOOGLE_MAPS_PLACES_NEW geocoder which uses the google.maps.places.PlaceAutocompleteElement widget (@marteinn)

### Fixed
- Replace postgres 13 to Wagtail compatible 15 in local development (@marteinn)
- Replace deprecated google.maps.Marker with google.maps.marker.AdvancedMarkerElement (@marteinn)
- Fix telepath path deprecation warning from Wagtail 7.1 (@marteinn)
- Drop support for Wagtail 6.2 from test matrix (@marteinn)
- Drop support for Wagtail 6.4 (@marteinn)

### Removed
- Drop support for EOL Wagtail 5.2 (@marteinn)
- Remove Autocomplete initialization from GOOGLE_MAPS geocoder (@marteinn)
- Remove deprecated GeoField, GeoPanel and GeoBlock (@marteinn)

### Breaking changes
- Supplying a non GeoAddress field to GoogleMapsField will no loger initialize a Places widget. instead pass a GeoAddress with geocoder `GOOGLE_MAPS_PLACES_NEW` or `GOOGLE_MAPS_PLACES`
- Geocoder `GOOGLE_MAPS` no longer includes Places autocomplete by default, instead use `GOOGLE_MAPS_PLACES_NEW` or `GOOGLE_MAPS_PLACES` geocoders
- Dropped deprecated GeoField, GeoPanel and GeoBlock. Instead use:
    - GeoField - Use GoogleMapsField
    - GeoPanel - Use GoogleMapsPanel
    - GeoBlock - Use GoogleMapsBlock

## [8.2.1] - 2025.02.09
### Fixed
- Add support for Wagtail 6.4 (@marteinn)
- Hide WidgetWithScript deprecation warning on Wagtail < 6 (@jorenham)

### Removed
- Drop support for Wagtail 6.2 (@marteinn)

## [8.2.0] - 2025.02.01
### Added
- Add support for Wagtail 6.0/6.1 (@katdom13)
- Add support for Wagtail 6.2 (@engineervix)
- Add error handling to geocoding fields (@marteinn)

### Fixed
- Fix rendering of MapsField when Point is a NoneType (@nickmoreton)
- Update CI testing matrix to test against python 3.9 to 3.13 (@nickmoreton)
- Update CI testing matrix to test against wagtail 5.2 to 6.3 (@nickmoreton)
- Update CI testing matrix to test against Django 4.2 to 5.1 (@nickmoreton)
- Update classifiers to include Django 5.1 and Python 3.13 (@nickmoreton)
- Update leaflet to 1.9.4 (@marteinn)
- Upgrade mapbox geocoding API to v6 (@marteinn)
- App test page descriptions to improve testing (@marteinn)

### Changed
- Implement stimulus approach to GoogleMapsField, GeocoderField, and LeafletField (@katdom13)

### Removed
- Drop support for Django 4.1 (@katdom13)
- Drop support for Wagtail < 5.2 (@katdom13)
- Drop testing around python 3.8 (@nickmoreton)

## [8.1.1] - 2023.12.29
### Fixed
- Fix invalid regex escape character causing a `SyntaxWarning` on Python 3.12 (@jorenham)
- Upgrade example docker image python version to 3.12 (@marteinn)

## [8.1.0] - 2023.12.22
### Added
- Add tests for Wagtail 5.1 (@katdom13)
- Add support for Wagtail 5.2 (@marteinn)
- Add support for Python 3.12 (@marteinn)

### Fixed
- Fix broken readme link (@wimfeijen)
- Include contribution guidelones in README (@marteinn)
- Throw Exception if geo string is invalid in GoogleMapsBlock to_python (@marteinn)

### Removed
- Drop support for Python 3.7 (@katdom13)
- Drop support for Wagtail 5.0 (@marteinn)
- Drop support for Wagtail 4.2 (@marteinn)

## [8.0.0] - 2023.05.21
### Fixed
- Add Wagtail 5.0 compability (@marteinn)
- Add MAPBOX_LANGUAGE setting to handle mobox language (@Pytsh)

### Removed
- Drop support for Wagtail < 4.1 (@marteinn)

## [7.0.0] - 2022.12.03
### Added
- Add Wagtail 4 compability (@katdom13)
- Add contribution documentation (@marteinn)

### Changed
- Update StreamFieldPanel to just FieldPanel in tests (@katdom13)
- Update StreamFields to have additional argument use_json_field in test (@katdom13)
- Rename wagtailgeowidget.edit_handlers to wagtailgeowidget.panels (@katdom13)
- Update imports in docs (@katdom13)

### Fixed
- Ensure setup() is only called after user focus if showEmptyLocation is true (@kleingeist)
- Add support for permissions on field panels (@unicode-it)

### Breaking changes
- `wagtailgeowidget.edit_handlers` has been renamed to `wagtailgeowidget.panels`


## [6.2.0] - 2022.07.03
### Added
- Add Wagtail 3 compability (@marteinn)
- Add French translations (@ThbtSprt)

### Changed
- Make GEO_WIDGET_EMPTY_LOCATION False by default (@marteinn)

### Removed
- Drop support for Wagtail 2.14 (@marteinn)

### Fixed
- Add support for running outside of docker with custom .env file in development (@marteinn)


## [6.1.0] - 2022.02.20
### Added
- Add geocoding support for Mapbox (Martin Sandström)
- Add Wagtail 2.16 support

### Fixed
- Fix: Replace ugettext with gettext (@mariusboe)
- Fix: Add documentation on leaflet settings (Martin Sandström)
- Fix: Replace test runniner with pytest
- Fix: Drop duplicated tests from wagtailgeowidget/tests


## [6.0.0] - 2022.02.06

### Added
- Add support for Leaflet with LeafletPanel/LeafletBlock (Martin Sandström)
- Add standalone block and panel for GoogleMaps (Martin Sandström)
- Add panel for address field (Martin Sandström)
- Add geocoding support for Nominatim (Martin Sandström)
- Add telepath to widgets (Martin Sandström)

### Changed
- Deprecate GeoPanel, GeoBlock and GeoWidget in favour of GoogleMapsPanel, GoogleMapsBlock and GoogleMapsWidget (Martin Sandström)
- Add Swedish translations (Martin Sandströms)

### Fixed
- Fix: Disable form submit on latlang field enter (Martin Sandström)
- Fix: Apply prettier formatting to all js (Martin Sandström)

### Removed
- Drop support for Wagtail < 2.14 (Martin Sandström)

### Note: Upgrading from 5 to 6

- Replace `GeoPanel` with `GoogleMapsPanel`
- Replace `GeoBlock` with `GoogleMapsBlock`
- Replace `FieldPanel('address')` with `GeoAddressPanel("address", geocoder=geocoders.GOOGLE_MAPS)`


## [5.3.0] - 2022.01.05

### Added
- Add persistant and user editable zoom for map widget (Martin Sandström)
- Enable loading Google Maps API key dynamically (Martin Sandström)
- Make it possible to hide latlng field for GeoBlock (@vladox)

### Fixed
- Fix: Solve issue with address not working streamfield in Wagtail 1.13+ (@vladox)
- Fix: Drop six dependency (Martin Sandström)


## [5.2.0] - 2022.01.04

### Removed
- Drop support for Python 3.6
- Drop support for EOL Wagtail


## [5.1.0] - 2020.11.21

### Added
- Implement setting for leaving location field empty (Andreas Bernacca)

### Fixed
- Update docs for services that needs to be activated (Timothy Allen)
- Fix: Move CI from Travis to Github Actions (Martin Sandström)

