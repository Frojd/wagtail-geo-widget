// Minimal stand-in for the parts of google.maps the widgets use. Geocoder
// requests are held until the test responds, so tests control their order.

export function createGoogleMapsFake() {
    const listeners = new Map();
    const triggered = [];
    const maps = [];
    const markers = [];
    const geocodeRequests = [];

    const event = {
        addListener(target, name, handler) {
            const key = listeners.get(target) || {};
            (key[name] = key[name] || []).push(handler);
            listeners.set(target, key);
        },
        trigger(target, name, ...args) {
            triggered.push({ target, name });
            const handlers = (listeners.get(target) || {})[name] || [];
            handlers.forEach((handler) => handler.apply(target, args));
        },
    };

    class LatLng {
        constructor(lat, lng) {
            this._lat = lat;
            this._lng = lng;
        }
        lat() {
            return this._lat;
        }
        lng() {
            return this._lng;
        }
    }

    class GoogleMap {
        constructor(div, options) {
            this.div = div;
            this.zoom = options.zoom;
            this.center = options.center;
            this.options = options;
            maps.push(this);
        }
        getDiv() {
            return this.div;
        }
        getZoom() {
            return this.zoom;
        }
        setZoom(zoom) {
            if (zoom === this.zoom) {
                return;
            }
            this.zoom = zoom;
            event.trigger(this, "zoom_changed");
        }
        setCenter(latLng) {
            this.center = latLng;
        }
    }

    class AdvancedMarkerElement {
        constructor(options) {
            this.position = options.position;
            this.map = options.map;
            this.options = options;
            markers.push(this);
        }
    }

    const GeocoderStatus = {
        OK: "OK",
        ZERO_RESULTS: "ZERO_RESULTS",
        OVER_QUERY_LIMIT: "OVER_QUERY_LIMIT",
        REQUEST_DENIED: "REQUEST_DENIED",
    };

    class Geocoder {
        geocode(request, callback) {
            geocodeRequests.push({
                request,
                respond(results, status) {
                    callback(results, status);
                },
                found(lat, lng) {
                    callback(
                        [{ geometry: { location: new LatLng(lat, lng) } }],
                        GeocoderStatus.OK
                    );
                },
                notFound() {
                    callback([], GeocoderStatus.ZERO_RESULTS);
                },
            });
        }
    }

    return {
        google: {
            maps: {
                LatLng,
                Map: GoogleMap,
                Geocoder,
                GeocoderStatus,
                event,
                marker: { AdvancedMarkerElement },
            },
        },
        maps,
        markers,
        geocodeRequests,
        triggered,
        drag(marker, lat, lng) {
            event.trigger(marker, "dragend", { latLng: new LatLng(lat, lng) });
        },
    };
}
