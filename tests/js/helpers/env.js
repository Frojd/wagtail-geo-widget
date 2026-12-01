import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { JSDOM } from "jsdom";
import { vi } from "vitest";

const root = fileURLToPath(new URL("../../../", import.meta.url));

const paths = {
    jquery: "node_modules/jquery/dist/jquery.js",
    leaflet: "node_modules/leaflet/dist/leaflet-src.js",
    geocoderField: "wagtailgeowidget/static/wagtailgeowidget/js/geocoder-field.js",
    leafletField: "wagtailgeowidget/static/wagtailgeowidget/js/leaflet-field.js",
    googleMapsField: "wagtailgeowidget/static/wagtailgeowidget/js/google-maps-field.js",
};

export const translations = {
    error_message_invalid_location: "Invalid location",
    success_address_geocoded: "Address has been successfully geo-coded",
    error_could_not_geocode_address: "Could not geocode address '%s'.",
    enter_location: "Enter a location",
    initialize_map: "Click here to initialize map",
};

// Widget files are ES5 global scripts, some with "use strict", so they must run
// as real script elements for their function declarations to become globals.
function loadScript(window, path) {
    const script = window.document.createElement("script");
    script.textContent = readFileSync(root + path, "utf8");
    window.document.head.appendChild(script);
}

export function jsonResponse(data) {
    return { json: () => Promise.resolve(data) };
}

// jsdom has no layout, so jQuery's :visible is always false without this.
export function makeVisible(element) {
    element.getClientRects = () => [{ width: 1, height: 1 }];
}

export function createEnv({ html = "", scripts = [], google = null } = {}) {
    vi.useFakeTimers();

    const dom = new JSDOM(`<!doctype html><html><head></head><body>${html}</body></html>`, {
        runScripts: "dangerously",
        // Vitest crashes reading "/" when an error stack points at "http://localhost/".
        url: "http://localhost/admin/pages/1/edit/",
    });
    const { window } = dom;

    window.fetch = vi.fn();
    if (google) {
        window.google = google.google;
    }
    loadScript(window, paths.jquery);
    scripts.forEach((name) => loadScript(window, paths[name]));

    return {
        window,
        document: window.document,
        $: window.$,
        fetch: window.fetch,
        cleanup() {
            window.close();
            vi.useRealTimers();
        },
    };
}
