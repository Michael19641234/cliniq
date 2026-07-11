import { GoogleMap, InfoWindow, Marker, useLoadScript } from "@react-google-maps/api";
import { useEffect, useMemo, useState } from "react";
import { useLocation } from "react-router-dom";

import { pharmaciesApi } from "../api/endpoints";

const DOUALA_CENTER = { lat: 4.0483, lng: 9.7043 };
const NEIGHBORHOODS = ["Akwa", "Akwa-Nord", "Bonanjo", "Bonapriso", "Bepanda", "Makepe", "Bali", "Deido", "Bonaberi"];
const MAP_CONTAINER_STYLE = { width: "100%", height: "100%" };

function directionsUrl(pharmacy) {
  return `https://www.google.com/maps/dir/?api=1&destination=${pharmacy.latitude},${pharmacy.longitude}`;
}

// WhatsApp click-to-chat: no API key/account needed, same free pattern as
// the Google Maps directions link above. Normalizes messy seed phone
// numbers (some with +237, some without) to a digit-only Cameroon MSISDN.
function whatsappUrl(pharmacy, message) {
  const digits = pharmacy.phone.replace(/\D/g, "");
  const withCountryCode = digits.startsWith("237") ? digits : `237${digits}`;
  return `https://wa.me/${withCountryCode}?text=${encodeURIComponent(message)}`;
}

// Google's classic mapfiles.google.com dot icons are an old, unreliable
// legacy asset that frequently fails to load in the current Maps JS SDK.
// Inline SVG data URIs render reliably with no external dependency.
function pinIconUrl(hexColor) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="32" height="40" viewBox="0 0 24 30">
    <path d="M12 0C6 0 1 5 1 11c0 8 11 19 11 19s11-11 11-19c0-6-5-11-11-11z" fill="${hexColor}" stroke="white" stroke-width="1.5"/>
    <circle cx="12" cy="11" r="4" fill="white"/>
  </svg>`;
  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`;
}

const PIN_ON_DUTY = pinIconUrl("#16a34a");
const PIN_REGULAR = pinIconUrl("#dc2626");
const PIN_USER = pinIconUrl("#2563eb");

export default function PharmacyFinder() {
  const { isLoaded } = useLoadScript({ googleMapsApiKey: import.meta.env.VITE_GOOGLE_MAPS_API_KEY || "" });
  const location = useLocation();
  const prescriptionSummary = location.state?.prescriptionSummary;
  const [userLocation, setUserLocation] = useState(null);
  const [geoDenied, setGeoDenied] = useState(false);
  const [neighborhood, setNeighborhood] = useState("");
  const [pharmacies, setPharmacies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    if (!navigator.geolocation) {
      setGeoDenied(true);
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => setUserLocation({ lat: pos.coords.latitude, lng: pos.coords.longitude }),
      () => setGeoDenied(true),
      { timeout: 8000 }
    );
  }, []);

  useEffect(() => {
    setLoading(true);
    const params = userLocation
      ? { lat: userLocation.lat, lng: userLocation.lng }
      : neighborhood
      ? { neighborhood }
      : {};
    pharmaciesApi.nearby(params).then((res) => {
      setPharmacies(res.data.results ?? res.data);
      setLoading(false);
    });
  }, [userLocation, neighborhood]);

  const mapCenter = useMemo(() => userLocation || DOUALA_CENTER, [userLocation]);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Nearest pharmacy</h1>
        <p className="text-sm text-slate-500 mt-1">Douala, Cameroon</p>
      </div>

      <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 text-xs text-amber-800">
        "On duty" status is a simulated rotation for this demo, not a live feed from the Ordre National des
        Pharmaciens. Always call ahead to confirm a pharmacy is open before travelling, especially at night.
      </div>

      {prescriptionSummary && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 text-sm text-blue-800">
          Sending a prescription -- pick a pharmacy below and tap "Send via WhatsApp" to share it.
        </div>
      )}

      {geoDenied && !userLocation && (
        <div className="bg-white border border-slate-200 rounded-lg p-3">
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Location unavailable -- pick your neighborhood
          </label>
          <select
            value={neighborhood}
            onChange={(e) => setNeighborhood(e.target.value)}
            className="w-full sm:w-64 rounded-md border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="">All neighborhoods</option>
            {NEIGHBORHOODS.map((n) => (
              <option key={n} value={n}>
                {n}
              </option>
            ))}
          </select>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="h-96 rounded-lg overflow-hidden border border-slate-200">
          {!import.meta.env.VITE_GOOGLE_MAPS_API_KEY ? (
            <div className="w-full h-full flex items-center justify-center bg-slate-50 text-sm text-slate-400 p-4 text-center">
              Map unavailable: set VITE_GOOGLE_MAPS_API_KEY in cdss-frontend/.env to enable the map.
            </div>
          ) : !isLoaded ? (
            <div className="w-full h-full flex items-center justify-center bg-slate-50 text-sm text-slate-400">
              Loading map...
            </div>
          ) : (
            <GoogleMap mapContainerStyle={MAP_CONTAINER_STYLE} center={mapCenter} zoom={12}>
              {userLocation && <Marker position={userLocation} icon={PIN_USER} title="Your location" />}
              {pharmacies.map((p) => (
                <Marker
                  key={p.id}
                  position={{ lat: p.latitude, lng: p.longitude }}
                  icon={p.on_duty_today ? PIN_ON_DUTY : PIN_REGULAR}
                  title={p.name}
                  onClick={() => setSelected(p)}
                />
              ))}
              {selected && (
                <InfoWindow position={{ lat: selected.latitude, lng: selected.longitude }} onCloseClick={() => setSelected(null)}>
                  <div className="text-sm">
                    <p className="font-semibold">{selected.name}</p>
                    <p>{selected.neighborhood}</p>
                    {selected.on_duty_today && <p className="text-green-700 font-medium">On duty today</p>}
                  </div>
                </InfoWindow>
              )}
            </GoogleMap>
          )}
        </div>

        <div className="space-y-2 max-h-96 overflow-y-auto">
          {loading && <p className="text-sm text-slate-400">Loading pharmacies...</p>}
          {!loading && pharmacies.length === 0 && <p className="text-sm text-slate-400">No pharmacies found.</p>}
          {pharmacies.map((p) => (
            <div
              key={p.id}
              className={`bg-white border rounded-lg p-3 ${p.on_duty_today ? "border-green-300" : "border-slate-200"}`}
            >
              <div className="flex items-center justify-between">
                <p className="font-semibold text-slate-800">{p.name}</p>
                {p.on_duty_today && (
                  <span className="text-xs font-medium rounded-full px-2 py-0.5 bg-green-100 text-green-700">
                    On duty today
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-500">
                {p.neighborhood}
                {p.distance_km != null && ` · ${p.distance_km} km away`}
                {p.is_24h && " · Open 24/7"}
              </p>
              {p.address && <p className="text-xs text-slate-400 mt-0.5">{p.address}</p>}
              {p.phone && <p className="text-xs text-slate-400">{p.phone}</p>}
              <div className="flex flex-wrap gap-2 mt-2">
                <a
                  href={directionsUrl(p)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-block text-xs font-medium text-blue-600 hover:text-blue-800 border border-blue-200 hover:bg-blue-50 rounded-md px-3 py-1.5"
                >
                  Get Directions
                </a>
                {prescriptionSummary && p.phone && (
                  <a
                    href={whatsappUrl(p, prescriptionSummary)}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-block text-xs font-medium text-green-700 hover:text-green-900 border border-green-200 hover:bg-green-50 rounded-md px-3 py-1.5"
                  >
                    Send via WhatsApp
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
