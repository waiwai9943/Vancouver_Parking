'use client';

import { MapContainer, TileLayer, Marker, Popup, ZoomControl, useMap, Circle, GeoJSON } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { useEffect, useState } from 'react';

// Fix for default marker icons missing in Next.js + Leaflet
const iconRetinaUrl = 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png';
const iconUrl = 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png';
const shadowUrl = 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png';

// Special red icon for the searched destination
const destIcon = new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
});

// Helper component to change map center dynamically when props change
function ChangeMapCenter({ center }: { center: [number, number] }) {
    const map = useMap();
    map.setView(center, 15);
    return null;
}

export default function ParkingMap({
    center,
    destName,
    spots,
    viewMode,
    searchRadius,
    showCurbVectors
}: {
    center: [number, number],
    destName?: string,
    spots: any[],
    viewMode: "markers" | "heatmap",
    searchRadius: number,
    showCurbVectors: boolean
}) {
    const [geoJsonData, setGeoJsonData] = useState<any>(null);

    // Stream Vancouver Block Outlines GeoJSON
    useEffect(() => {
        if (!showCurbVectors || geoJsonData) return;

        fetch("https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/block-outlines/exports/geojson?limit=5000")
            .then(res => res.json())
            .then(data => setGeoJsonData(data))
            .catch(e => console.error("Failed fetching block vectors:", e));
    }, [showCurbVectors]);

    // Force icon override for Leaflet in Next.js
    useEffect(() => {
        // Leaflet icon bug workaround for React
        delete (L.Icon.Default.prototype as any)._getIconUrl;
        L.Icon.Default.mergeOptions({
            iconRetinaUrl,
            iconUrl,
            shadowUrl,
        });
    }, []);

    // Helper to get color based on operator
    const getMarkerHtml = (operator: string) => {
        let bgColor = "bg-blue-500";
        if (operator === "EasyPark") bgColor = "bg-orange-500";
        else if (operator === "Indigo Neo") bgColor = "bg-purple-600";
        else if (operator === "City of Vancouver") bgColor = "bg-slate-600";
        else if (operator === "Free Parking") bgColor = "bg-emerald-500";
        else if (operator === "Impark") bgColor = "bg-indigo-900";

        return `<div class="relative w-8 h-8 flex justify-center items-center">
                  <div class="absolute ${bgColor} w-6 h-6 rounded-full shadow-md border-2 border-white flex justify-center items-center text-white font-bold text-[10px]">P</div>
                  <div class="absolute w-2 h-2 ${bgColor} rotate-45 -bottom-1 z-[-1]"></div>
                </div>`;
    };

    // Calculate Heatmap Extremes
    const validSpots = spots.filter(s => s.hourly_rate != null);
    const maxRate = validSpots.length > 0 ? Math.max(...validSpots.map(s => s.hourly_rate)) : 10;
    const minRate = validSpots.length > 0 ? Math.min(...validSpots.map(s => s.hourly_rate)) : 0;
    const rateRange = (maxRate - minRate) || 1;

    return (
        <MapContainer
            center={center}
            zoom={14}
            style={{ height: '100%', width: '100%', zIndex: 0 }}
            zoomControl={false} // Disable default so we can position it bottom right
        >
            <TileLayer
                attribution='&copy; <a href="https://carto.com/attributions">CARTO</a>'
                url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
            />
            <ZoomControl position="bottomright" />

            {/* Component to dynamically read props and move map */}
            <ChangeMapCenter center={center} />

            {/* Vector Curbs from GeoJSON */}
            {showCurbVectors && geoJsonData && (
                <GeoJSON
                    key={geoJsonData.features?.length}
                    data={geoJsonData}
                    style={() => ({
                        color: '#06b6d4',
                        weight: 2,
                        opacity: 0.5,
                        fillOpacity: 0
                    })}
                />
            )}

            {/* Search Radius Bounding Box */}
            <Circle
                center={center}
                radius={searchRadius}
                pathOptions={{ color: '#3b82f6', fillColor: '#3b82f6', fillOpacity: 0.04, weight: 1.5, dashArray: "4 6" }}
            />

            {/* Render Destination Marker if searched */}
            {destName && (
                <Marker position={center} icon={destIcon}>
                    <Popup className="rounded-lg shadow-sm">
                        <div className="font-sans">
                            <strong className="text-slate-900 text-sm">📍 Destination</strong>
                            <div className="text-slate-600 text-xs mt-1">{destName}</div>
                        </div>
                    </Popup>
                </Marker>
            )}

            {/* Live Data Markers */}
            {spots.map(spot => {
                let isHeatmap = viewMode === "heatmap" && spot.hourly_rate != null;

                // If heatmap mode but no rate, hide it or fall through? We'll hide it.
                if (viewMode === "heatmap" && spot.hourly_rate == null) return null;

                let color = "hsl(120, 100%, 40%)"; // fallback green
                if (isHeatmap) {
                    // Normalize between 0 and 1 using Math.max(minRate, 0.1) as baseline to avoid 0 div
                    const normalized = (spot.hourly_rate - Math.max(minRate, 0.1)) / Math.max(rateRange, 0.1);
                    const hue = Math.max(0, Math.min(125, (1 - normalized) * 125));
                    color = `hsl(${hue}, 95%, 45%)`;
                }

                const renderPopupContent = () => (
                    <div className="font-sans">
                        <div className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">{spot.operator}</div>
                        <strong className="text-slate-900 text-sm leading-tight block mt-1">{spot.lot_name}</strong>
                        <div className="text-slate-500 text-xs mt-1 mb-2">{spot.address}</div>
                        {spot.hourly_rate === 0 ? (
                            <div className="text-emerald-700 font-bold text-[11px] py-1 px-2 bg-emerald-50 rounded border border-emerald-500 inline-block uppercase tracking-wide">
                                FREE
                            </div>
                        ) : spot.hourly_rate !== null && spot.hourly_rate !== undefined ? (
                            <div className="text-slate-700 font-bold text-[11px] py-1 px-2 bg-slate-50 rounded border border-slate-200 inline-block">
                                ${spot.hourly_rate.toFixed(2)} / hr
                            </div>
                        ) : null}
                        {spot.daily_maximum !== null && spot.daily_maximum !== undefined && spot.daily_maximum > 0 && (
                            <div className="text-blue-700 font-bold text-[11px] py-1 px-2 mt-1 mx-1 bg-blue-50 rounded border border-blue-100 inline-block">
                                Max ${spot.daily_maximum.toFixed(2)}
                            </div>
                        )}
                    </div>
                );

                if (isHeatmap) {
                    return (
                        <Circle
                            key={`heat-${spot.id}`}
                            center={[spot.lat, spot.lon]}
                            radius={40} // 40 meter radius for heatmap blobs
                            pathOptions={{ fillColor: color, color: color, weight: 1, fillOpacity: 0.6 }}
                        >
                            <Popup className="rounded-lg shadow-sm min-w-[200px]">
                                {renderPopupContent()}
                            </Popup>
                        </Circle>
                    )
                }

                const customIcon = L.divIcon({
                    html: getMarkerHtml(spot.operator),
                    className: "",
                    iconSize: [32, 32],
                    iconAnchor: [16, 32],
                    popupAnchor: [0, -32]
                });

                return (
                    <Marker key={spot.id} position={[spot.lat, spot.lon]} icon={customIcon}>
                        <Popup className="rounded-lg shadow-sm min-w-[200px]">
                            {renderPopupContent()}
                        </Popup>
                    </Marker>
                )
            })}
        </MapContainer >
    );
}
