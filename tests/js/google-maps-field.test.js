import { afterEach, describe, expect, test, vi } from "vitest";
import { createEnv, makeVisible, translations } from "./helpers/env.js";
import { createGoogleMapsFake } from "./helpers/google-maps-fake.js";

const html = `
    <input id="id_address" type="text">
    <input id="id_zoom" type="text">
    <input id="id_location" type="hidden">
    <input id="id_location_latlng" type="text">
    <div id="id_location_map"></div>
`;

describe("GoogleMapsField", () => {
    let env;
    let gm;
    let el;

    afterEach(() => env.cleanup());

    function setup({ addressAttrs = "", zoomValue = "", ...options } = {}) {
        gm = createGoogleMapsFake();
        env = createEnv({
            html: html
                .replace('id="id_address"', `id="id_address" ${addressAttrs}`)
                .replace('id="id_zoom"', `id="id_zoom" value="${zoomValue}"`),
            scripts: ["googleMapsField"],
            google: gm,
        });
        new env.window.GoogleMapsField({
            id: "id_location",
            defaultLocation: { lat: "59.3293", lng: "18.0686" },
            zoom: 7,
            srid: 4326,
            addressSelector: "#id_address",
            zoomSelector: "#id_zoom",
            showEmptyLocation: false,
            translations,
            mapId: "map-id",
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

    function messagesAfter(field) {
        const result = [];
        let node = field.nextElementSibling;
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
        const position = gm.markers[0].position;
        return [position.lat(), position.lng()];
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
            expect(gm.maps[0].getZoom()).toBe(7);
        });

        test("uses an existing zoom field value for the map", () => {
            setup({ zoomValue: "12" });

            expect(gm.maps[0].getZoom()).toBe(12);
            expect(el.zoom.value).toBe("12");
        });

        test("with showEmptyLocation the map is hidden and created on first focus", () => {
            setup({ showEmptyLocation: true });

            expect(el.map.style.display).toBe("none");
            expect(el.address.placeholder).toBe(translations.enter_location);
            expect(el.latLng.placeholder).toBe(translations.initialize_map);
            expect(gm.maps).toHaveLength(0);

            el.address.focus();
            el.latLng.focus();

            expect(el.map.style.display).toBe("block");
            expect(gm.maps).toHaveLength(1);
        });

        test("recentres the map from the lat/lng field once the map becomes visible", async () => {
            setup();
            await vi.advanceTimersByTimeAsync(3000);
            expect(gm.triggered.map((t) => t.name)).not.toContain("resize");

            el.latLng.value = "1.5,2.5";
            makeVisible(el.map);
            await vi.advanceTimersByTimeAsync(1000);

            expect(gm.triggered.map((t) => t.name)).toContain("resize");
            expect(markerPosition()).toEqual([1.5, 2.5]);
            expect(vi.getTimerCount()).toBe(0);
        });
    });

    describe("marker", () => {
        test("dragging writes the location to the saved value and lat/lng field", () => {
            setup();

            gm.drag(gm.markers[0], 57.7, 11.97);

            expect(el.source.value).toBe("SRID=4326;POINT(11.97 57.7)");
            expect(el.latLng.value).toBe("57.7,11.97");
            expect(gm.maps[0].center.lat()).toBe(57.7);
        });

        test("dragging close to the equator shows and saves the location without exponents", () => {
            setup();

            gm.drag(gm.markers[0], 0.0000001, 18.0686);

            expect(el.source.value).toBe("SRID=4326;POINT(18.0686 0.0000001)");
            expect(el.latLng.value).toBe("0.0000001,18.0686");
        });
    });

    describe("stored location", () => {
        test("a location stored with exponents is parsed", () => {
            setup();

            const struct = env.window.GoogleMapsField.locationStringToStruct("SRID=4326;POINT(1e-7 59.3)");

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

        test("invalid coordinates show a warning and keep the saved value", () => {
            setup();

            type(el.latLng, "abc");

            expect(messagesAfter(el.latLng)).toEqual([
                { type: "warning", text: translations.error_message_invalid_location },
            ]);
            expect(el.source.value).toBe("");
        });

        test("fixing invalid coordinates removes the warning", () => {
            setup();

            type(el.latLng, "abc");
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

            gm.maps[0].setZoom(12);

            expect(el.zoom.value).toBe("12");
        });

        test("Enter in the zoom field applies the zoom to the map", () => {
            setup();

            el.zoom.value = "10";
            const event = pressEnter(el.zoom);

            expect(event.defaultPrevented).toBe(true);
            expect(gm.maps[0].getZoom()).toBe(10);
            expect(el.zoom.value).toBe("10");
        });
    });

    describe("address lookup with its own geocoder", () => {
        test("waits 400ms after the last keystroke and looks up the latest text", async () => {
            setup();

            type(el.address, "Stock");
            await vi.advanceTimersByTimeAsync(300);
            type(el.address, "Stockholm");
            await vi.advanceTimersByTimeAsync(399);
            expect(gm.geocodeRequests).toHaveLength(0);

            await vi.advanceTimersByTimeAsync(1);
            expect(gm.geocodeRequests.map((r) => r.request.address)).toEqual(["Stockholm"]);
        });

        test("a found address moves the map, writes the saved value and shows a success message", async () => {
            setup();

            type(el.address, "Gothenburg");
            await vi.advanceTimersByTimeAsync(400);
            gm.geocodeRequests[0].found(57.7, 11.97);

            expect(markerPosition()).toEqual([57.7, 11.97]);
            expect(el.latLng.value).toBe("57.7,11.97");
            expect(el.source.value).toBe("SRID=4326;POINT(11.97 57.7)");
            expect(messagesAfter(el.address)).toEqual([
                { type: "info", text: translations.success_address_geocoded },
            ]);

            await vi.advanceTimersByTimeAsync(3000);
            expect(messagesAfter(el.address)).toEqual([]);
        });

        test("no results shows a warning naming the address and keeps the saved value", async () => {
            setup();

            type(el.address, "Nowhere");
            await vi.advanceTimersByTimeAsync(400);
            gm.geocodeRequests[0].notFound();

            expect(messagesAfter(el.address)).toEqual([
                { type: "warning", text: "Could not geocode address 'Nowhere'." },
            ]);
            expect(el.source.value).toBe("");
        });

        test("a warning shown within 3s of a success stays", async () => {
            setup();

            type(el.address, "Gothenburg");
            await vi.advanceTimersByTimeAsync(400);
            gm.geocodeRequests[0].found(57.7, 11.97);
            type(el.address, "Nowhere");
            await vi.advanceTimersByTimeAsync(400);
            gm.geocodeRequests[1].notFound();
            await vi.advanceTimersByTimeAsync(3000);

            expect(messagesAfter(el.address)).toEqual([
                { type: "warning", text: "Could not geocode address 'Nowhere'." },
            ]);
        });

        test("a geocoder error shows the status", async () => {
            setup();

            type(el.address, "Stockholm");
            await vi.advanceTimersByTimeAsync(400);
            gm.geocodeRequests[0].respond([], "OVER_QUERY_LIMIT");

            expect(messagesAfter(el.address)).toEqual([
                { type: "warning", text: "Google Maps Error: OVER_QUERY_LIMIT" },
            ]);
        });

        test("a geocoder error without results shows the status", async () => {
            setup();

            type(el.address, "Stockholm");
            await vi.advanceTimersByTimeAsync(400);
            gm.geocodeRequests[0].respond(null, "REQUEST_DENIED");

            expect(messagesAfter(el.address)).toEqual([
                { type: "warning", text: "Google Maps Error: REQUEST_DENIED" },
            ]);
        });

        test("clearing the address removes the message and does not look up", async () => {
            setup();

            type(el.address, "Nowhere");
            await vi.advanceTimersByTimeAsync(400);
            gm.geocodeRequests[0].notFound();
            type(el.address, "");
            await vi.advanceTimersByTimeAsync(1000);

            expect(messagesAfter(el.address)).toEqual([]);
            expect(gm.geocodeRequests).toHaveLength(1);
        });

        test("blocks Enter", () => {
            setup();

            expect(pressEnter(el.address).defaultPrevented).toBe(true);
        });
    });

    describe("address field with a GeocoderField", () => {
        test("does not look up itself and follows searchGeocoded instead", async () => {
            setup({ addressAttrs: 'data-geocoder-field-geocoder-value="nominatim"' });

            type(el.address, "Stockholm");
            await vi.advanceTimersByTimeAsync(1000);
            expect(gm.geocodeRequests).toHaveLength(0);

            env.$(el.address).trigger("searchGeocoded", [{ lat: "1.5", lng: "2.5" }]);

            expect(markerPosition()).toEqual([1.5, 2.5]);
            expect(el.latLng.value).toBe("1.5,2.5");
            expect(el.source.value).toBe("SRID=4326;POINT(2.5 1.5)");
        });
    });
});
