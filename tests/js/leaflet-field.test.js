import { afterEach, describe, expect, test } from "vitest";
import { createEnv, translations } from "./helpers/env.js";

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
            tileLayer: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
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
