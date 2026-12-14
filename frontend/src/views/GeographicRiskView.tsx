import React, { useEffect, useRef } from 'react';
import { useApp } from '../context/AppContext';
import { EmptyState } from '../components/common/EmptyState';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import { MapPin, Info } from 'lucide-react';
import L from 'leaflet';

export const GeographicRiskView: React.FC = () => {
  const { analysis } = useApp();
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);

  const locationSummaries = analysis?.location_summaries || [];

  // Check if any locations have valid latitude and longitude
  const validGeoPoints = locationSummaries.filter(
    (loc) =>
      loc.latitude !== null &&
      loc.latitude !== undefined &&
      !isNaN(loc.latitude) &&
      loc.longitude !== null &&
      loc.longitude !== undefined &&
      !isNaN(loc.longitude)
  );

  const hasCoordinates = validGeoPoints.length > 0;

  useEffect(() => {
    if (!hasCoordinates || !mapContainerRef.current) return;

    // Cleanup previous map if exists
    if (mapInstanceRef.current) {
      mapInstanceRef.current.remove();
      mapInstanceRef.current = null;
    }

    // Calculate center
    const avgLat =
      validGeoPoints.reduce((sum, p) => sum + (p.latitude || 0), 0) / validGeoPoints.length;
    const avgLon =
      validGeoPoints.reduce((sum, p) => sum + (p.longitude || 0), 0) / validGeoPoints.length;

    // Initialize Leaflet map
    const map = L.map(mapContainerRef.current, {
      center: [avgLat, avgLon],
      zoom: 6,
      zoomControl: true,
      attributionControl: false,
    });

    mapInstanceRef.current = map;

    // Add CartoDB Dark Matter tile layer
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      maxZoom: 18,
      subdomains: 'abcd',
    }).addTo(map);

    // Calculate maximum cases for relative radius scaling
    const maxCases = Math.max(...validGeoPoints.map((p) => p.total_cases), 1);

    // Plot circle markers for each valid location
    validGeoPoints.forEach((point) => {
      const radius = Math.max(6, Math.min(28, (point.total_cases / maxCases) * 26 + 6));
      const color =
        point.total_cases > maxCases * 0.6
          ? '#FF5E5B'
          : point.total_cases > maxCases * 0.3
          ? '#F4B942'
          : '#54E6C1';

      const circle = L.circleMarker([point.latitude!, point.longitude!], {
        radius,
        fillColor: color,
        color: '#FFFFFF',
        weight: 1,
        opacity: 0.9,
        fillOpacity: 0.65,
      }).addTo(map);

      circle.bindPopup(`
        <div style="background: #131C25; color: #F3F7FA; padding: 6px; font-family: Inter, sans-serif; font-size: 12px; border-radius: 4px;">
          <strong style="color: #54E6C1; font-size: 13px;">${point.location}</strong><br/>
          <div style="margin-top: 4px; color: #98A7B5;">
            Cases: <span style="color: #FFFFFF; font-weight: bold;">${point.total_cases.toLocaleString()}</span><br/>
            Daily Mean: ${point.average_cases}<br/>
            Coordinates: ${point.latitude?.toFixed(4)}, ${point.longitude?.toFixed(4)}
          </div>
        </div>
      `);
    });

    // Fit bounds to include all markers
    if (validGeoPoints.length > 1) {
      const bounds = L.latLngBounds(
        validGeoPoints.map((p) => [p.latitude!, p.longitude!])
      );
      map.fitBounds(bounds, { padding: [30, 30] });
    }

    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, [hasCoordinates, validGeoPoints]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary tracking-tight">
          Geographic Risk Console
        </h1>
        <p className="text-xs text-text-secondary mt-1">
          Spatial distribution of outbreak clusters, regional vulnerability, and location telemetry.
        </p>
      </div>

      {/* Primary Map Visual */}
      <div className="console-panel p-5">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <MapPin className="w-4 h-4 text-accent" />
            <h2 className="text-sm font-semibold text-text-primary">
              Spatial Outbreak Intensity Map
            </h2>
          </div>
          <span className="text-[10px] text-text-muted uppercase tracking-wider font-semibold">
            {validGeoPoints.length} Geocoded Areas
          </span>
        </div>

        {hasCoordinates ? (
          <div className="relative">
            <div
              ref={mapContainerRef}
              className="h-[440px] w-full rounded border border-border-subtle bg-bg-workspace"
              style={{ zIndex: 1 }}
            />
            {/* Map Legend */}
            <div
              className="absolute bottom-4 right-4 bg-bg-panel/90 backdrop-blur border border-border-subtle p-3 rounded text-[11px] space-y-1.5 shadow-lg"
              style={{ zIndex: 1000 }}
            >
              <div className="text-text-muted font-bold uppercase tracking-wider text-[10px]">
                Regional Risk Intensity
              </div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-[#FF5E5B]" />
                <span className="text-text-secondary">High Outbreak Volume</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-[#F4B942]" />
                <span className="text-text-secondary">Moderate Volume</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-[#54E6C1]" />
                <span className="text-text-secondary">Controlled / Low</span>
              </div>
            </div>
          </div>
        ) : (
          <div className="p-8 text-center bg-bg-workspace rounded border border-border-subtle">
            <div className="flex items-center justify-center gap-2 text-status-info text-xs mb-2">
              <Info className="w-4 h-4" />
              <span className="font-semibold">Geographic Coordinates Unavailable</span>
            </div>
            <p className="text-xs text-text-muted max-w-lg mx-auto">
              The active dataset does not include valid latitude and longitude coordinates. Spatial
              intensity mapping is disabled to prevent fabrication of location markers. A tabular
              regional summary is provided below.
            </p>
          </div>
        )}
      </div>

      {/* Regional Summary Table */}
      <div className="console-panel p-5">
        <h2 className="text-sm font-semibold text-text-primary mb-3">
          Regional Outbreak Summaries
        </h2>
        {locationSummaries.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                  <th className="py-2.5 px-3">District / Region</th>
                  <th className="py-2.5 px-3">Cumulative Cases</th>
                  <th className="py-2.5 px-3">Daily Mean</th>
                  <th className="py-2.5 px-3">Peak Single Day</th>
                  <th className="py-2.5 px-3">Coordinates (Lat, Lon)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-subtle">
                {locationSummaries.map((loc) => {
                  const coordStr =
                    loc.latitude !== null && loc.longitude !== null
                      ? `${loc.latitude?.toFixed(4)}, ${loc.longitude?.toFixed(4)}`
                      : 'Unavailable';
                  return (
                    <tr key={loc.location} className="hover:bg-bg-elevated/40">
                      <td className="py-2.5 px-3 font-semibold text-text-primary">
                        {loc.location}
                      </td>
                      <td className="py-2.5 px-3 font-mono font-bold text-accent">
                        {loc.total_cases.toLocaleString()}
                      </td>
                      <td className="py-2.5 px-3 text-text-secondary">{loc.average_cases}</td>
                      <td className="py-2.5 px-3 text-text-secondary">{loc.peak_cases}</td>
                      <td className="py-2.5 px-3 font-mono text-text-muted">{coordStr}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="No Location Telemetry Available"
            message="Active dataset contains zero location summaries."
          />
        )}
      </div>

      <AcademicDisclaimer />
    </div>
  );
};
