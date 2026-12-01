import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import { createEnv, jsonResponse, translations } from "./helpers/env.js";

describe("NominatimGeocoderField", () => {
    let env;
    let input;

    beforeEach(() => {
        env = createEnv({
            html: '<input id="id_address" type="text">',
            scripts: ["geocoderField"],
        });
        new env.window.NominatimGeocoderField({ id: "id_address", translations });
        input = env.document.getElementById("id_address");
    });

    afterEach(() => env.cleanup());

    function type(value) {
        input.value = value;
        input.dispatchEvent(new env.window.Event("input", { bubbles: true }));
    }

    function messages() {
        return [...env.document.querySelectorAll(".help-block")].map((el) => ({
            type: el.classList.contains("help-warning") ? "warning" : "info",
            text: el.textContent,
        }));
    }

    test("waits 1s after the last keystroke before searching", async () => {
        env.fetch.mockReturnValue(new Promise(() => {}));

        type("Stock");
        await vi.advanceTimersByTimeAsync(600);
        type("Stockholm");
        await vi.advanceTimersByTimeAsync(999);
        expect(env.fetch).not.toHaveBeenCalled();

        await vi.advanceTimersByTimeAsync(1);
        expect(env.fetch).toHaveBeenCalledTimes(1);
        const url = new URL(env.fetch.mock.calls[0][0]);
        expect(url.searchParams.get("q")).toBe("Stockholm");
    });

    test("sends the origin as Referer, as required by the Nominatim usage policy", async () => {
        env.fetch.mockReturnValue(new Promise(() => {}));

        type("Stockholm");
        await vi.advanceTimersByTimeAsync(1000);

        expect(env.fetch.mock.calls[0][1]).toMatchObject({
            referrerPolicy: "strict-origin-when-cross-origin",
        });
    });

    test("does not search when the field is cleared", async () => {
        type("Stockholm");
        type("");
        await vi.advanceTimersByTimeAsync(2000);

        expect(env.fetch).not.toHaveBeenCalled();
    });

    test("emits searchGeocoded with the first result and shows a success message", async () => {
        env.fetch.mockResolvedValue(
            jsonResponse([
                { lat: "59.33", lon: "18.06" },
                { lat: "57.70", lon: "11.97" },
            ])
        );
        const geocoded = vi.fn();
        env.$(input).on("searchGeocoded", (_e, latLng) => geocoded(latLng));

        type("Stockholm");
        await vi.advanceTimersByTimeAsync(1000);

        expect(geocoded).toHaveBeenCalledWith({ lat: "59.33", lng: "18.06" });
        expect(messages()).toEqual([
            { type: "info", text: translations.success_address_geocoded },
        ]);
    });

    test("success message disappears after 3s", async () => {
        env.fetch.mockResolvedValue(jsonResponse([{ lat: "59.33", lon: "18.06" }]));

        type("Stockholm");
        await vi.advanceTimersByTimeAsync(1000);
        await vi.advanceTimersByTimeAsync(2999);
        expect(messages()).toHaveLength(1);

        await vi.advanceTimersByTimeAsync(1);
        expect(messages()).toEqual([]);
    });

    test("shows a warning naming the query when nothing is found", async () => {
        env.fetch.mockResolvedValue(jsonResponse([]));
        const geocoded = vi.fn();
        env.$(input).on("searchGeocoded", geocoded);

        type("Nowhere");
        await vi.advanceTimersByTimeAsync(1000);

        expect(geocoded).not.toHaveBeenCalled();
        expect(messages()).toEqual([
            { type: "warning", text: "Could not geocode address 'Nowhere'." },
        ]);
    });

    test("a warning shown within 3s of a success stays", async () => {
        env.fetch.mockResolvedValueOnce(jsonResponse([{ lat: "59.33", lon: "18.06" }]));
        env.fetch.mockResolvedValueOnce(jsonResponse([]));

        type("Stockholm");
        await vi.advanceTimersByTimeAsync(1000);
        type("Nowhere");
        await vi.advanceTimersByTimeAsync(1000);
        await vi.advanceTimersByTimeAsync(3000);

        expect(messages()).toEqual([
            { type: "warning", text: "Could not geocode address 'Nowhere'." },
        ]);
    });

    test("clearing the field removes the message", async () => {
        env.fetch.mockResolvedValue(jsonResponse([]));

        type("Nowhere");
        await vi.advanceTimersByTimeAsync(1000);
        type("");

        expect(messages()).toEqual([]);
    });

    test("blocks Enter so the page form is not submitted", () => {
        const event = new env.window.KeyboardEvent("keydown", {
            keyCode: 13,
            bubbles: true,
            cancelable: true,
        });
        input.dispatchEvent(event);

        expect(event.defaultPrevented).toBe(true);
    });
});
