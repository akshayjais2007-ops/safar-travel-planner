import React, { useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import type { ItineraryResponse } from '../types/safar';

interface SafarMapProps {
  itinerary: ItineraryResponse;
  selectedStopOrder: number | null;
  onSelectStop: (order: number) => void;
}

export const SafarMap: React.FC<SafarMapProps> = ({
  itinerary,
  selectedStopOrder,
  onSelectStop,
}) => {
  const mapElRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const markersRef = useRef<Map<number, L.Marker>>(new Map());
  const layerGroupRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!mapElRef.current || mapRef.current) return;

    const map = L.map(mapElRef.current, {
      center: [itinerary.start_coords.lat, itinerary.start_coords.lon],
      zoom: 13,
      scrollWheelZoom: false,
    });

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map);

    const group = L.layerGroup().addTo(map);
    mapRef.current = map;
    layerGroupRef.current = group;

    return () => {
      map.remove();
      mapRef.current = null;
      layerGroupRef.current = null;
      markersRef.current.clear();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const group = layerGroupRef.current;
    if (!map || !group) return;

    group.clearLayers();
    markersRef.current.clear();

    const coords: L.LatLngExpression[] = [
      [itinerary.start_coords.lat, itinerary.start_coords.lon],
    ];

    const startIcon = L.divIcon({
      className: '',
      html: `<div style="background:#0F071A;color:#EDE2FA;border:2px solid #FFFFFF;padding:3px 9px;border-radius:9999px;font-weight:700;font-size:10px;letter-spacing:0.06em;box-shadow:0 6px 16px rgba(15,7,26,0.35);white-space:nowrap;">START</div>`,
      iconSize: [54, 24],
      iconAnchor: [27, 12],
    });

    L.marker([itinerary.start_coords.lat, itinerary.start_coords.lon], {
      icon: startIcon,
    })
      .bindPopup(
        `<div style="font-family:Inter,sans-serif;"><strong style="font-size:13px;color:#14141A;">Starting Point</strong><br/><span style="font-size:11px;color:#595053;">${itinerary.start_coords.label}</span></div>`
      )
      .addTo(group);

    itinerary.stops.forEach((stop) => {
      coords.push([stop.lat, stop.lon]);
      const isSelected = selectedStopOrder === stop.order;
      const bg = isSelected ? '#3B0764' : '#6C10BC';
      const label = String(stop.order).padStart(2, '0');

      const stopIcon = L.divIcon({
        className: '',
        html: `<div style="background:${bg};color:#FFFFFF;border:2px solid #FFFFFF;width:30px;height:30px;border-radius:9999px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12px;box-shadow:0 6px 16px rgba(108,16,188,0.4);">${label}</div>`,
        iconSize: [30, 30],
        iconAnchor: [15, 15],
      });

      const stopTotal =
        stop.food_cost_group +
        stop.entry_cost_group +
        stop.activity_cost_group +
        stop.shopping_allowance_group;
      const costText =
        stopTotal > 0 ? `₹${Math.round(stopTotal).toLocaleString('en-IN')}` : 'Free (Public Entry)';

      const marker = L.marker([stop.lat, stop.lon], { icon: stopIcon })
        .bindPopup(
          `<div style="font-family:Inter,sans-serif;min-width:170px;">
            <div style="font-size:10px;font-weight:700;text-transform:uppercase;color:#6C10BC;">${stop.phase} · ${stop.time_slot}</div>
            <div style="font-weight:700;font-size:13px;color:#14141A;margin:2px 0;">${stop.name}</div>
            <div style="font-size:11px;color:#595053;">${stop.category} · <strong>${costText}</strong></div>
          </div>`
        )
        .on('click', () => onSelectStop(stop.order))
        .addTo(group);

      markersRef.current.set(stop.order, marker);
    });

    // Primary Brand Purple Route Polyline
    L.polyline(coords, {
      color: '#6C10BC',
      weight: 4,
      opacity: 0.92,
    }).addTo(group);

    // Return Leg Dashed Polyline
    const lastStop = itinerary.stops[itinerary.stops.length - 1];
    if (lastStop) {
      L.polyline(
        [
          [lastStop.lat, lastStop.lon],
          [itinerary.start_coords.lat, itinerary.start_coords.lon],
        ],
        {
          color: '#3B0764',
          weight: 3,
          dashArray: '7, 7',
          opacity: 0.75,
        }
      ).addTo(group);
    }

    const bounds = L.latLngBounds(coords);
    map.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
  }, [itinerary, selectedStopOrder, onSelectStop]);

  useEffect(() => {
    const map = mapRef.current;
    if (!map || selectedStopOrder === null) return;
    const stop = itinerary.stops.find((s) => s.order === selectedStopOrder);
    const marker = markersRef.current.get(selectedStopOrder);
    if (stop) {
      map.flyTo([stop.lat, stop.lon], Math.max(map.getZoom(), 14), { duration: 0.6 });
    }
    if (marker) {
      marker.openPopup();
    }
  }, [selectedStopOrder, itinerary.stops]);

  return (
    <div className="vedam-card overflow-hidden">
      <div className="px-4 py-3 bg-[#0F071A] text-white flex items-center justify-between text-xs font-semibold">
        <span>Live Route Map · {itinerary.city}</span>
        <span className="text-[#EDE2FA]">{itinerary.stops.length} Stops + Return</span>
      </div>
      <div ref={mapElRef} className="w-full h-[360px] lg:h-[440px]" />
      <div className="px-4 py-2.5 bg-[#F6F0FC] border-t border-zinc-200 flex flex-wrap items-center justify-between gap-2 text-[11px] font-medium text-[#595053]">
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-1 rounded-full bg-[#6C10BC] inline-block" /> Day Route
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-0.5 border-t-2 border-dashed border-[#3B0764] inline-block" />{' '}
          Return Leg
        </span>
        <span className="text-[#71717A]">Click pin or stop card to sync</span>
      </div>
    </div>
  );
};
