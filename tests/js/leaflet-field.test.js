import { afterEach, describe, expect, test, vi } from "vitest";
import { createEnv, makeVisible, translations } from "./helpers/env.js";

const html = `
    <input id="id_address" type="text">
    <input id="id_zoom" type="text">
    <input id="id_location" type="hidden">
    <input id="id_location_latlng" type="text">
    <div id="id_location_map"></div>
`;

const tileLayer = "https://tile.openstreetmap.org/{z}/{x}/{y}.png";

describe("LeafletField", () => {
    let env;
    let field;
    let el;

    afterEach(() => env.cleanup());

    function setup({ zoomValue = "", ...options } = {}) {
        env = createEnv({
            html: html.replace('id="id_zoom"', `id="id_zoom" value="${zoomValue}"`),
            scripts: ["leaflet", "leafletField"],
        });
        field = new env.window.LeafletField({
            id: "id_location",
            defaultLocation: { lat: "59.3293", lng: "18.0686" },
            zoom: 7,
            srid: 4326,
            addressSelector: "#id_address",
            zoomSelector: "#id_zoom",
            showEmptyLocation: false,
            translations,
            tileLayer,
            ...options,
        });
        el = {
            address: env.document.getElementById("id_address"),
            zoom: env.document.getElementById("id_zoom"),
            source: env.document.getElementById("id_location"),
            latLng: env.document.getElementById("id_location_latlng"),
            map: env.document.getElementById("id_location_map"),
        };
    }

    function type(input, value) {
        input.value = value;
        input.dispatchEvent(new env.window.Event("input", { bubbles: true }));
    }

    function pressEnter(input) {
        const event = new env.window.KeyboardEvent("keydown", {
            keyCode: 13,
            bubbles: true,
            cancelable: true,
        });
        input.dispatchEvent(event);
        return event;
    }

    function messagesAfter(input) {
        const result = [];
        let node = input.nextElementSibling;
        while (node && node.classList.contains("help-block")) {
            result.push({
                type: node.classList.contains("help-warning") ? "warning" : "info",
                text: node.textContent,
            });
            node = node.nextElementSibling;
        }
        return result;
    }

    function markerPosition() {
        const { lat, lng } = field.marker.getLatLng();
        return [lat, lng];
    }

    describe("initial state", () => {
        test("shows the default location in the lat/lng field without writing it to the saved value", () => {
            setup();

            expect(el.latLng.value).toBe("59.3293,18.0686");
            expect(markerPosition()).toEqual([59.3293, 18.0686]);
            expect(el.source.value).toBe("");
        });

        test("fills an empty zoom field with the configured zoom", () => {
            setup();

            expect(el.zoom.value).toBe("7");
            expect(field.map.getZoom()).toBe(7);
        });

        test("uses an existing zoom field value for the map", () => {
            setup({ zoomValue: "12" });

            expect(field.map.getZoom()).toBe(12);
            expect(el.zoom.value).toBe("12");
        });

        test("with showEmptyLocation the map is hidden and created on first focus", () => {
            setup({ showEmptyLocation: true });

            expect(el.map.style.display).toBe("none");
            expect(el.address.placeholder).toBe(translations.enter_location);
            expect(el.latLng.placeholder).toBe(translations.initialize_map);
            expect(el.map.classList.contains("leaflet-container")).toBe(false);

            el.address.focus();
            const map = field.map;
            el.latLng.focus();

            expect(el.map.style.display).toBe("block");
            expect(el.map.classList.contains("leaflet-container")).toBe(true);
            expect(field.map).toBe(map);
        });

        test("recentres the map from the lat/lng field once the map becomes visible", async () => {
            setup();
            el.latLng.value = "1.5,2.5";
            await vi.advanceTimersByTimeAsync(3000);
            expect(markerPosition()).toEqual([59.3293, 18.0686]);

            makeVisible(el.map);
            await vi.advanceTimersByTimeAsync(1000);

            expect(markerPosition()).toEqual([1.5, 2.5]);

            el.latLng.value = "3.5,4.5";
            await vi.advanceTimersByTimeAsync(3000);
            expect(markerPosition()).toEqual([1.5, 2.5]);
        });
    });

    describe("marker", () => {
        test("dragging writes the location to the saved value and lat/lng field", () => {
            setup();

            field.marker.setLatLng([57.7, 11.97]);
            field.marker.fire("dragend");

            expect(el.source.value).toBe("SRID=4326;POINT(11.97 57.7)");
            expect(el.latLng.value).toBe("57.7,11.97");
        });

        test("dragging close to the equator shows and saves the location without exponents", () => {
            setup();

            field.marker.setLatLng([0.0000001, 18.0686]);
            field.marker.fire("dragend");

            expect(el.source.value).toBe("SRID=4326;POINT(18.0686 0.0000001)");
            expect(el.latLng.value).toBe("0.0000001,18.0686");
        });
    });

    describe("stored location", () => {
        test("a location stored with exponents is parsed", () => {
            setup();

            const struct = env.window.LeafletField.locationStringToStruct("SRID=4326;POINT(1e-7 59.3)");

            expect(struct).toEqual({ srid: "4326", defaultLocation: { lng: "1e-7", lat: "59.3" } });
        });
    });

    describe("lat/lng field", () => {
        test("valid coordinates move the marker and write the saved value", () => {
            setup();

            type(el.latLng, "1.5,2.5");

            expect(markerPosition()).toEqual([1.5, 2.5]);
            expect(el.source.value).toBe("SRID=4326;POINT(2.5 1.5)");
            expect(messagesAfter(el.latLng)).toEqual([]);
        });

        test("invalid coordinates show a warning and keep the marker and saved value", () => {
            setup();

            type(el.latLng, "abc,def");

            expect(messagesAfter(el.latLng)).toEqual([
                { type: "warning", text: translations.error_message_invalid_location },
            ]);
            expect(el.source.value).toBe("");
            expect(markerPosition()).toEqual([59.3293, 18.0686]);
        });

        test("text without a comma shows a warning", () => {
            setup();

            type(el.latLng, "abc");

            expect(messagesAfter(el.latLng)).toEqual([
                { type: "warning", text: translations.error_message_invalid_location },
            ]);
        });

        test("fixing invalid coordinates removes the warning", () => {
            setup();

            type(el.latLng, "abc,def");
            type(el.latLng, "1,2");

            expect(messagesAfter(el.latLng)).toEqual([]);
        });

        test("blocks Enter", () => {
            setup();

            expect(pressEnter(el.latLng).defaultPrevented).toBe(true);
        });
    });

    describe("zoom", () => {
        test("zooming the map updates the zoom field", () => {
            setup();

            field.map.setZoom(12);

            expect(el.zoom.value).toBe("12");
        });

        test("Enter in the zoom field applies the zoom to the map", () => {
            setup();

            el.zoom.value = "10";
            const event = pressEnter(el.zoom);

            expect(event.defaultPrevented).toBe(true);
            expect(field.map.getZoom()).toBe(10);
            expect(el.zoom.value).toBe("10");
        });
    });

    describe("address field", () => {
        test("follows searchGeocoded from a GeocoderField", () => {
            setup();

            env.$(el.address).trigger("searchGeocoded", [{ lat: 1.5, lng: 2.5 }]);

            expect(markerPosition()).toEqual([1.5, 2.5]);
            expect(el.latLng.value).toBe("1.5,2.5");
            expect(el.source.value).toBe("SRID=4326;POINT(2.5 1.5)");
        });
    });
});

describe("LeafletField tile layer", () => {
    let env;

    afterEach(() => env.cleanup());

    function tileLayerOptions(userOptions) {
        env = createEnv({
            html: `
                <input id="id_location" type="hidden">
                <input id="id_location_latlng" type="text">
                <div id="id_location_map"></div>
            `,
            scripts: ["leaflet", "leafletField"],
        });
        const field = new env.window.LeafletField({
            id: "id_location",
            defaultLocation: { lat: 59.3293, lng: 18.0686 },
            zoom: 7,
            showEmptyLocation: true,
            translations,
            tileLayer,
            tileLayerOptions: userOptions,
        });
        field.initMap(field.mapEl, field.defaultLocation);

        let options;
        field.map.eachLayer((layer) => {
            if (layer instanceof env.window.L.TileLayer) {
                options = layer.options;
            }
        });
        return options;
    }

    test("sends the origin as Referer when the user only sets attribution", () => {
        const options = tileLayerOptions({ attribution: "OSM" });

        expect(options.referrerPolicy).toBe("strict-origin-when-cross-origin");
        expect(options.attribution).toBe("OSM");
    });

    test("lets the user override the referrer policy", () => {
        const options = tileLayerOptions({ referrerPolicy: "no-referrer" });

        expect(options.referrerPolicy).toBe("no-referrer");
    });
});
