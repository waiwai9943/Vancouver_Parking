'use client';

import { useState, useEffect } from 'react';
import { Search, MapPin, Navigation, Loader2 } from 'lucide-react';
import dynamic from 'next/dynamic';

const MapWithNoSSR = dynamic(() => import('@/components/Map'), {
  ssr: false,
  loading: () => (
    <div className="absolute inset-0 flex items-center justify-center flex-col bg-slate-100">
      <div className="w-10 h-10 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
      <p className="mt-4 text-slate-600 font-medium">Loading free map tiles...</p>
    </div>
  )
});

export default function Home() {
  const [searchQuery, setSearchQuery] = useState('');
  const [mapCenter, setMapCenter] = useState<[number, number]>([49.2827, -123.1207]); // Default: Downtown Vancouver
  const [destName, setDestName] = useState<string | undefined>(undefined);
  const [isSearching, setIsSearching] = useState(false);
  const [spots, setSpots] = useState<any[]>([]);
  const [viewMode, setViewMode] = useState<"markers" | "heatmap">("heatmap");
  const [searchRadius, setSearchRadius] = useState<number>(1500);
  const [showCurbVectors, setShowCurbVectors] = useState<boolean>(true);

  // Fetch live parking data when center changes
  useEffect(() => {
    fetch(`http://127.0.0.1:8000/api/parking/search?lat=${mapCenter[0]}&lon=${mapCenter[1]}&radius=${searchRadius}`)
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data)) setSpots(data);
      })
      .catch(console.error);
  }, [mapCenter[0], mapCenter[1], destName, searchRadius]);

  // Use OpenStreetMap Nominatim API for free geocoding
  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    try {
      const locationQuery = encodeURIComponent(searchQuery + ", Greater Vancouver, BC");
      const res = await fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${locationQuery}&limit=1`);
      const data = await res.json();

      if (data && data.length > 0) {
        setMapCenter([parseFloat(data[0].lat), parseFloat(data[0].lon)]);
        setDestName(data[0].display_name.split(',')[0]); // Grab just the first part of the returned name
      } else {
        alert("Location not found in Greater Vancouver. Please try a different search term.");
      }
    } catch (err) {
      console.error(err);
      alert("Error searching for location. Please check your network connection.");
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="flex h-screen w-full bg-slate-950 overflow-hidden font-sans selection:bg-blue-500/30 relative">

      {/* Map Area Background (Base Layer) */}
      <main className="absolute inset-0 z-0">
        <MapWithNoSSR
          center={mapCenter}
          destName={destName}
          spots={spots}
          viewMode={viewMode}
          searchRadius={searchRadius}
          showCurbVectors={showCurbVectors}
        />
      </main>

      {/* Premium Floating Glass Sidebar */}
      <aside className="absolute top-4 left-4 bottom-4 w-[420px] bg-slate-900/85 backdrop-blur-2xl border border-white/10 shadow-[0_8px_32px_rgba(0,0,0,0.6)] z-[1000] flex flex-col rounded-3xl overflow-hidden pointer-events-auto">
        <div className="p-6 border-b border-white/10 pb-6 bg-gradient-to-b from-blue-900/20 to-transparent">
          <h1 className="text-3xl font-extrabold text-white tracking-tight mb-1 bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-300">
            Park<span className="font-light text-slate-300">Vancouver</span>
          </h1>
          <p className="text-sm text-slate-400 mb-6">Real-time geospatial parking intelligence.</p>

          <form onSubmit={handleSearch} className="relative">
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <Search className="h-4 w-4 text-slate-400" />
            </div>
            <input
              type="text"
              className="block w-full pl-10 pr-24 py-3 border border-white/10 rounded-xl leading-5 bg-white/5 placeholder-slate-500 text-white font-bold focus:outline-none focus:bg-white/10 focus:ring-2 focus:ring-blue-500/50 sm:text-sm transition-all duration-300 backdrop-blur-md"
              placeholder="Search destination (e.g. BC Place)"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              disabled={isSearching}
            />
            <button
              type="submit"
              disabled={isSearching || !searchQuery.trim()}
              className="absolute inset-y-1.5 right-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold px-3 py-1.5 rounded-lg disabled:opacity-50 transition-colors flex items-center shadow-[0_0_15px_rgba(37,99,235,0.4)]"
            >
              {isSearching ? <Loader2 className="h-4 w-4 animate-spin text-white" /> : "Search"}
            </button>
          </form>

          {/* View Mode Toggle */}
          <div className="mt-5 flex items-center space-x-1 border border-white/10 bg-white/5 p-1 rounded-xl shadow-inner">
            <button
              onClick={() => setViewMode("markers")}
              className={`flex-1 py-2 text-[13px] font-bold rounded-lg transition-all duration-300 ${viewMode === 'markers' ? 'bg-white/10 text-white shadow-md border border-white/20' : 'text-slate-400 hover:text-slate-200'}`}
            >
              Pin Markers
            </button>
            <button
              onClick={() => setViewMode("heatmap")}
              className={`flex-1 py-2 text-[13px] font-bold rounded-lg transition-all duration-300 ${viewMode === 'heatmap' ? 'bg-red-500/20 text-red-300 shadow-[0_0_15px_rgba(239,68,68,0.2)] border border-red-500/30' : 'text-slate-400 hover:text-slate-200'}`}
            >
              Price Heatmap
            </button>
          </div>

          {/* Radius Slider with Walking Estimates */}
          <div className="mt-6 border-t border-white/10 pt-5">
            <div className="flex justify-between items-center mb-3">
              <label className="text-[13px] font-bold text-slate-300 tracking-tight">Search Limit</label>
              <div className="bg-blue-900/40 text-blue-300 px-2 py-0.5 rounded-md text-xs font-bold border border-blue-500/20 shadow-sm flex items-center space-x-1">
                <span>{searchRadius >= 1000 ? `${(searchRadius / 1000).toFixed(1)} km` : `${searchRadius} m`}</span>
              </div>
            </div>

            {/* Quick Walking Distance Toggles */}
            <div className="flex space-x-2 mb-4">
              <button
                onClick={() => setSearchRadius(400)}
                className={`flex-1 py-1.5 text-xs font-bold rounded-lg border transition-all ${searchRadius === 400 ? 'bg-blue-600/90 text-white border-blue-500/50 shadow-[0_0_10px_rgba(37,99,235,0.4)]' : 'bg-white/5 text-slate-400 border-white/5 hover:bg-white/10 hover:text-slate-200'}`}
              >
                5 min walk
              </button>
              <button
                onClick={() => setSearchRadius(800)}
                className={`flex-1 py-1.5 text-xs font-bold rounded-lg border transition-all ${searchRadius === 800 ? 'bg-blue-600/90 text-white border-blue-500/50 shadow-[0_0_10px_rgba(37,99,235,0.4)]' : 'bg-white/5 text-slate-400 border-white/5 hover:bg-white/10 hover:text-slate-200'}`}
              >
                10 min walk
              </button>
              <button
                onClick={() => setSearchRadius(1200)}
                className={`flex-1 py-1.5 text-xs font-bold rounded-lg border transition-all ${searchRadius === 1200 ? 'bg-blue-600/90 text-white border-blue-500/50 shadow-[0_0_10px_rgba(37,99,235,0.4)]' : 'bg-white/5 text-slate-400 border-white/5 hover:bg-white/10 hover:text-slate-200'}`}
              >
                15 min walk
              </button>
            </div>

            <input
              type="range"
              min="200"
              max="10000"
              step="100"
              value={searchRadius}
              onChange={(e) => setSearchRadius(Number(e.target.value))}
              className="w-full h-1.5 bg-slate-700/50 rounded-lg appearance-none cursor-pointer accent-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/30"
            />
            <div className="flex justify-between text-[10px] font-bold text-slate-500 mt-2 uppercase tracking-wider items-center">
              <span>0.2 km</span>
              <span className="text-blue-300 bg-blue-900/30 px-1.5 py-0.5 rounded border border-blue-500/20">~{Math.round(searchRadius / 80)} min walk</span>
              <span>10 km</span>
            </div>

            {/* GeoJSON Edge Vector Toggle */}
            <div className="mt-5 pt-4 border-t border-white/10">
              <label className="flex items-center space-x-3 cursor-pointer group">
                <div className={`w-10 h-5 flex items-center rounded-full p-1 transition-colors duration-300 ${showCurbVectors ? 'bg-blue-600' : 'bg-slate-700'}`}>
                  <div className={`bg-white w-3 h-3 rounded-full shadow-md transform transition-transform duration-300 ${showCurbVectors ? 'translate-x-5' : ''}`}></div>
                </div>
                <input type="checkbox" checked={showCurbVectors} onChange={() => setShowCurbVectors(!showCurbVectors)} className="hidden" />
                <span className="text-[13px] font-semibold text-slate-300 group-hover:text-white transition-colors">Project Continuous Outlines</span>
              </label>
            </div>
          </div>
        </div>

        {/* Results Area */}
        <div className="flex-1 overflow-y-auto p-4 space-y-3 custom-scrollbar">
          <p className="text-xs font-bold text-slate-500 uppercase tracking-wider pl-1 mb-2 flex justify-between items-center">
            <span>{spots.length} nearby spots</span>
            {isSearching && <span className="flex items-center text-blue-400"><Loader2 className="w-3 h-3 animate-spin mr-1" /> Searching</span>}
          </p>
          {spots.slice(0, 50).map((spot, i) => (
            <div key={i} className="p-4 rounded-2xl border border-white/10 hover:border-blue-500/50 bg-white/5 hover:bg-white/10 shadow-[0_4px_20px_rgba(0,0,0,0.2)] cursor-pointer transition-all duration-300 group hover:-translate-y-0.5">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-bold text-white group-hover:text-blue-300 transition-colors leading-tight pr-2">
                  {spot.lot_name}
                </h3>
                <span className="inline-flex items-center px-2 py-0.5 rounded text-[9px] uppercase font-extrabold bg-white/10 text-slate-300 whitespace-nowrap border border-white/5">
                  {spot.operator}
                </span>
              </div>
              <p className="text-sm text-slate-400 mb-4 flex items-start leading-snug">
                <MapPin className="h-4 w-4 mr-1.5 mt-0.5 flex-shrink-0 text-blue-400" />
                <span className="line-clamp-2">{spot.address}</span>
              </p>
              <div className="flex justify-between items-center text-sm">
                <div className="flex items-center space-x-2">
                  {spot.hourly_rate === 0 ? (
                    <span className="font-extrabold text-emerald-400 bg-emerald-900/30 px-2 py-1 rounded-md border border-emerald-500/30 text-[11px] uppercase tracking-wide shadow-[0_0_10px_rgba(16,185,129,0.1)]">FREE</span>
                  ) : spot.hourly_rate !== null && spot.hourly_rate !== undefined ? (
                    <span className="font-black text-white px-2 py-1 bg-white/10 rounded-md border border-white/5 text-sm">
                      ${spot.hourly_rate.toFixed(2)} <span className="font-medium text-slate-400 text-[11px]">/ hr</span>
                    </span>
                  ) : (
                    <span className="font-semibold text-slate-500 text-xs px-2 py-1 bg-white/5 rounded-md">Rate Unknown</span>
                  )}
                  {spot.daily_maximum !== null && spot.daily_maximum !== undefined && spot.daily_maximum > 0 && (
                    <span className="text-[10px] font-bold bg-blue-900/30 text-blue-300 px-2 py-1 rounded-md border border-blue-500/20 hidden sm:inline-block">Max ${spot.daily_maximum.toFixed(2)}</span>
                  )}
                </div>
                {spot.distance_meters && (
                  <button className="text-blue-300 font-bold text-[11px] hover:text-white transition-colors flex items-center bg-blue-600/20 px-2.5 py-1 rounded-full border border-blue-500/30">
                    <Navigation className="h-3 w-3 mr-1" /> {spot.distance_meters}m
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </aside>
    </div>
  );
}
