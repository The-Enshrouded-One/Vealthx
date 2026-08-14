import React, { useEffect, useRef, useState, useCallback } from "react";
import {
  Layers,
  ExternalLink,
  CheckCircle2,
  AlertTriangle,
  Compass,
  Download,
  MapPin,
  Sparkles,
  Maximize2,
  Navigation,
  Globe,
  Info,
  Layers as LayersIcon,
  Eye,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import { FactBadge } from "./FactBadge";

export interface ParcelMapItem {
  parcel_id: string;
  survey_number: string;
  hissa_number: string;
  village_name: string;
  area_formatted: string;
  area_sqm: number;
  recorded_owner: string;
  historical_owner: string;
  match_confidence: number;
  geometry_status: string;
  source_urls: { bhoomi?: string; kaveri?: string; dishank?: string };
  coordinates: number[][]; // [long, lat] pairs in WGS84 EPSG:4326
  is_demo?: boolean;
}

interface MapViewerProps {
  parcels: ParcelMapItem[];
  selectedParcelId?: string;
  onSelectParcel?: (parcel: ParcelMapItem) => void;
  onDownloadKml?: (parcelId: string) => void;
  onDownloadGeoJson?: (parcelId: string) => void;
}

// Default Karnataka geographic center (Mandya / Srirangapatna context: Palahalli village)
const DEFAULT_CENTER: [number, number] = [76.6890, 12.4211]; // [lng, lat]
const DEFAULT_ZOOM = 15;

// Free, open-source basemap tile styles requiring no API key or credit card
const BASEMAP_STYLES = {
  dark: {
    name: "Dark Canvas",
    style: "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
  },
  streets: {
    name: "OSM Streets",
    style: {
      version: 8,
      sources: {
        "osm-tiles": {
          type: "raster",
          tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
          tileSize: 256,
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        },
      },
      layers: [
        {
          id: "osm-tiles-layer",
          type: "raster",
          source: "osm-tiles",
          minzoom: 0,
          maxzoom: 19,
        },
      ],
    },
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  },
  satellite: {
    name: "Satellite Imagery",
    style: {
      version: 8,
      sources: {
        "esri-satellite": {
          type: "raster",
          tiles: ["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"],
          tileSize: 256,
          attribution: "Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community",
        },
      },
      layers: [
        {
          id: "esri-satellite-layer",
          type: "raster",
          source: "esri-satellite",
          minzoom: 0,
          maxzoom: 19,
        },
      ],
    },
    attribution: "Tiles &copy; Esri &mdash; Source: Esri, Maxar, Earthstar Geographics",
  },
};

export const MapViewer: React.FC<MapViewerProps> = ({
  parcels,
  selectedParcelId,
  onSelectParcel,
  onDownloadKml,
  onDownloadGeoJson,
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const hoveredFeatureIdRef = useRef<string | number | null>(null);

  // State
  const [activeBasemap, setActiveBasemap] = useState<"dark" | "streets" | "satellite">("dark");
  const [activeModalParcel, setActiveModalParcel] = useState<ParcelMapItem | null>(
    parcels.length > 0 ? parcels[0] : null
  );
  const [currentCoords, setCurrentCoords] = useState<{ lat: number; lng: number; zoom: number }>({
    lat: DEFAULT_CENTER[1],
    lng: DEFAULT_CENTER[0],
    zoom: DEFAULT_ZOOM,
  });

  // Convert parcel list to GeoJSON FeatureCollection
  const buildGeoJsonData = useCallback((): GeoJSON.FeatureCollection => {
    return {
      type: "FeatureCollection",
      features: parcels
        .filter((p) => p.coordinates && p.coordinates.length >= 3)
        .map((p, idx) => ({
          type: "Feature",
          id: idx + 1,
          properties: {
            parcel_id: p.parcel_id,
            survey_number: p.survey_number,
            hissa_number: p.hissa_number,
            survey_label: `Sy ${p.survey_number}/${p.hissa_number}`,
            village_name: p.village_name,
            area_formatted: p.area_formatted,
            area_sqm: p.area_sqm,
            recorded_owner: p.recorded_owner,
            historical_owner: p.historical_owner,
            match_confidence: p.match_confidence,
            geometry_status: p.geometry_status,
            is_demo: p.is_demo || false,
          },
          geometry: {
            type: "Polygon",
            coordinates: [p.coordinates],
          },
        })),
    };
  }, [parcels]);

  // Synchronize Cadastral Layers onto the active map style
  const syncCadastralLayers = useCallback(() => {
    const map = mapRef.current;
    if (!map) return;

    const geojsonData = buildGeoJsonData();

    // If source exists, update data; otherwise add source and layers
    if (map.getSource("cadastral-parcels")) {
      const source = map.getSource("cadastral-parcels") as maplibregl.GeoJSONSource;
      source.setData(geojsonData);
    } else {
      map.addSource("cadastral-parcels", {
        type: "geojson",
        data: geojsonData,
        generateId: true,
      });

      // 1. Cadastral Polygon Fill Layer
      map.addLayer({
        id: "parcel-fill",
        type: "fill",
        source: "cadastral-parcels",
        paint: {
          "fill-color": [
            "case",
            ["boolean", ["feature-state", "selected"], false],
            "#059669",
            ["boolean", ["feature-state", "hover"], false],
            "#34d399",
            "#10b981",
          ],
          "fill-opacity": [
            "case",
            ["boolean", ["feature-state", "selected"], false],
            0.6,
            ["boolean", ["feature-state", "hover"], false],
            0.45,
            0.3,
          ],
        },
      });

      // 2. Cadastral Polygon Line Border Layer
      map.addLayer({
        id: "parcel-line",
        type: "line",
        source: "cadastral-parcels",
        paint: {
          "line-color": [
            "case",
            ["boolean", ["feature-state", "selected"], false],
            "#6ee7b7",
            ["boolean", ["feature-state", "hover"], false],
            "#34d399",
            "#10b981",
          ],
          "line-width": [
            "case",
            ["boolean", ["feature-state", "selected"], false],
            3.5,
            ["boolean", ["feature-state", "hover"], false],
            2.5,
            2,
          ],
        },
      });

      // 3. Cadastral Label Layer (visible at zoom >= 13)
      map.addLayer({
        id: "parcel-label",
        type: "symbol",
        source: "cadastral-parcels",
        minzoom: 13,
        layout: {
          "text-field": ["get", "survey_label"],
          "text-size": 11,
          "text-anchor": "center",
          "text-allow-overlap": false,
        },
        paint: {
          "text-color": "#ffffff",
          "text-halo-color": "#06090e",
          "text-halo-width": 2,
        },
      });

      // Interaction: Hover
      map.on("mousemove", "parcel-fill", (e) => {
        if (e.features && e.features.length > 0) {
          map.getCanvas().style.cursor = "pointer";
          const featId = e.features[0].id;
          if (hoveredFeatureIdRef.current !== null && hoveredFeatureIdRef.current !== featId) {
            map.setFeatureState(
              { source: "cadastral-parcels", id: hoveredFeatureIdRef.current },
              { hover: false }
            );
          }
          if (featId !== undefined) {
            hoveredFeatureIdRef.current = featId;
            map.setFeatureState({ source: "cadastral-parcels", id: featId }, { hover: true });
          }
        }
      });

      map.on("mouseleave", "parcel-fill", () => {
        map.getCanvas().style.cursor = "";
        if (hoveredFeatureIdRef.current !== null) {
          map.setFeatureState(
            { source: "cadastral-parcels", id: hoveredFeatureIdRef.current },
            { hover: false }
          );
          hoveredFeatureIdRef.current = null;
        }
      });

      // Interaction: Click
      map.on("click", "parcel-fill", (e) => {
        if (e.features && e.features.length > 0) {
          const props = e.features[0].properties;
          const clickedParcel = parcels.find((p) => p.parcel_id === props.parcel_id);
          if (clickedParcel) {
            setActiveModalParcel(clickedParcel);
            if (onSelectParcel) onSelectParcel(clickedParcel);
          }
        }
      });
    }

    // Auto-fit geographic bounds to all parcels
    if (parcels.length > 0) {
      const bounds = new maplibregl.LngLatBounds();
      let hasCoords = false;
      parcels.forEach((p) => {
        if (p.coordinates && p.coordinates.length >= 3) {
          p.coordinates.forEach((c) => {
            bounds.extend([c[0], c[1]]);
            hasCoords = true;
          });
        }
      });

      if (hasCoords) {
        map.fitBounds(bounds, { padding: 60, maxZoom: 17, duration: 800 });
      }
    }
  }, [parcels, buildGeoJsonData, onSelectParcel]);

  // Initialize MapLibre Map instance
  useEffect(() => {
    if (!mapContainerRef.current) return;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: BASEMAP_STYLES[activeBasemap].style as any,
      center: DEFAULT_CENTER,
      zoom: DEFAULT_ZOOM,
      attributionControl: false,
    });

    // Map controls
    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");
    map.addControl(new maplibregl.FullscreenControl(), "top-right");
    map.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-left");

    // Real-time Coordinate & Viewport tracker
    map.on("move", () => {
      const center = map.getCenter();
      setCurrentCoords({
        lat: Number(center.lat.toFixed(5)),
        lng: Number(center.lng.toFixed(5)),
        zoom: Number(map.getZoom().toFixed(1)),
      });
    });

    // Load cadastral parcel layers once the basemap style is loaded
    map.on("load", () => {
      syncCadastralLayers();
    });

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []); // Mount once

  // Handle Basemap Switcher
  const handleBasemapChange = (styleKey: "dark" | "streets" | "satellite") => {
    setActiveBasemap(styleKey);
    const map = mapRef.current;
    if (!map) return;

    map.setStyle(BASEMAP_STYLES[styleKey].style as any);
    map.once("style.load", () => {
      syncCadastralLayers();
    });
  };

  // Sync parcels or active selection changes
  useEffect(() => {
    const map = mapRef.current;
    if (map && map.isStyleLoaded()) {
      syncCadastralLayers();
    }
  }, [parcels, selectedParcelId, syncCadastralLayers]);

  // Zoom directly to selected parcel
  const handleZoomToParcel = (parcel: ParcelMapItem) => {
    const map = mapRef.current;
    if (!map || !parcel.coordinates || parcel.coordinates.length < 3) return;

    const bounds = new maplibregl.LngLatBounds();
    parcel.coordinates.forEach((c) => bounds.extend([c[0], c[1]]));
    map.fitBounds(bounds, { padding: 80, maxZoom: 17, duration: 1000 });
  };

  // Reset to default Karnataka view
  const handleResetView = () => {
    const map = mapRef.current;
    if (!map) return;
    map.flyTo({ center: DEFAULT_CENTER, zoom: DEFAULT_ZOOM, duration: 1000 });
  };

  return (
    <div className="w-full space-y-4">
      {/* Map Canvas Shell */}
      <div className="relative w-full h-[500px] bg-[#06090e] rounded-2xl overflow-hidden border border-white/10 shadow-2xl group">
        {/* MapLibre DOM Node */}
        <div ref={mapContainerRef} className="w-full h-full" />

        {/* Top-Left Live Coordinate HUD */}
        <div className="absolute top-4 left-4 z-20 flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#06090e]/90 border border-white/10 backdrop-blur-md text-[10px] font-mono text-slate-300 shadow-lg">
          <Compass className="w-3.5 h-3.5 text-emerald-400" />
          <span>
            Lat: {currentCoords.lat}&deg; N &bull; Lng: {currentCoords.lng}&deg; E &bull; Zoom: {currentCoords.zoom}x
          </span>
        </div>

        {/* Top-Center Basemap Switcher */}
        <div className="absolute top-4 left-1/2 -translate-x-1/2 z-20 flex items-center gap-1 bg-[#06090e]/90 backdrop-blur-md p-1 rounded-xl border border-white/10 shadow-lg text-xs font-mono">
          <button
            onClick={() => handleBasemapChange("dark")}
            className={`px-2.5 py-1 rounded-lg transition-all ${activeBasemap === "dark"
              ? "bg-emerald-600 text-white font-bold shadow-sm"
              : "text-slate-400 hover:text-slate-200"
              }`}
          >
            Dark Canvas
          </button>
          <button
            onClick={() => handleBasemapChange("streets")}
            className={`px-2.5 py-1 rounded-lg transition-all ${activeBasemap === "streets"
              ? "bg-emerald-600 text-white font-bold shadow-sm"
              : "text-slate-400 hover:text-slate-200"
              }`}
          >
            OSM Streets
          </button>
          <button
            onClick={() => handleBasemapChange("satellite")}
            className={`px-2.5 py-1 rounded-lg transition-all flex items-center gap-1 ${activeBasemap === "satellite"
              ? "bg-emerald-600 text-white font-bold shadow-sm"
              : "text-slate-400 hover:text-slate-200"
              }`}
          >
            <Layers className="w-3 h-3" />
            <span>Satellite</span>
          </button>
        </div>

        {/* Bottom-Right Fit All / Reset View Button */}
        <div className="absolute bottom-4 right-4 z-20 flex items-center gap-2">
          <button
            onClick={handleResetView}
            className="px-3 py-1.5 rounded-xl bg-[#06090e]/90 hover:bg-[#111a2a] text-slate-200 border border-white/10 backdrop-blur-md text-[11px] font-mono flex items-center gap-1.5 shadow-lg transition-colors"
          >
            <Navigation className="w-3 h-3 text-blue-400" />
            <span>Reset View</span>
          </button>
        </div>

        {/* Bottom-Left Cadastral Layer Info Badge */}
        <div className="absolute bottom-4 left-4 z-20 bg-[#06090e]/90 backdrop-blur-md px-3 py-1.5 rounded-xl border border-white/10 text-[11px] text-slate-300 flex items-center gap-3 shadow-lg">
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            <span className="font-mono">{parcels.length} Cadastral Polygons</span>
          </div>
          <span className="text-slate-600">&bull;</span>
          <span className="text-slate-400 font-mono text-[10px]">WGS84 EPSG:4326</span>
          <span className="text-slate-600">&bull;</span>
          <span className="text-emerald-400 font-mono text-[10px] font-semibold">MAPLIBRE GL</span>
        </div>
      </div>
      x
      {/* Selected Parcel Deep-Dive Inspection Card */}
      <AnimatePresence mode="wait">
        {activeModalParcel && (
          <motion.div
            key={activeModalParcel.parcel_id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
            className="surface-panel p-5 sm:p-6 rounded-2xl border border-white/10 shadow-2xl space-y-4"
          >
            {/* Header: Survey ID & Extent */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-white/10 pb-3">
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="text-base sm:text-lg font-bold text-slate-100 flex items-center gap-1.5">
                    <MapPin className="w-4 h-4 text-emerald-400" />
                    <span>
                      Cadastral Survey {activeModalParcel.survey_number}/{activeModalParcel.hissa_number}
                    </span>
                  </h3>
                  <FactBadge category="RECORDED_FACT" text="REVENUE RECORD" />
                </div>
                <p className="text-xs text-slate-400 mt-0.5 font-mono">
                  Village: {activeModalParcel.village_name} &bull; Extent: {activeModalParcel.area_formatted} ({activeModalParcel.area_sqm.toLocaleString()} sq m)
                </p>
              </div>

              <div className="flex items-center gap-2">
                <span className="text-xs font-mono font-semibold px-2.5 py-1 rounded-md bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                  Match Confidence: {activeModalParcel.match_confidence}%
                </span>
              </div>
            </div>

            {/* 3-Column Attributes Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              <div className="p-3.5 surface-card rounded-xl border border-white/5 space-y-1">
                <div className="text-slate-400 text-[11px] font-medium">Recorded Owner (Bhoomi Live RTC)</div>
                <div className="text-sm font-bold text-slate-100 tracking-tight">
                  {activeModalParcel.recorded_owner}
                </div>
                <FactBadge category="RECORDED_FACT" />
              </div>

              <div className="p-3.5 surface-card rounded-xl border border-white/5 space-y-1">
                <div className="text-slate-400 text-[11px] font-medium">Historical Owner Match</div>
                <div className="text-sm font-bold text-slate-100 tracking-tight">
                  {activeModalParcel.historical_owner}
                </div>
                <FactBadge category="MATCHED_INFO" />
              </div>

              <div className="p-3.5 surface-card rounded-xl border border-white/5 space-y-1">
                <div className="text-slate-400 text-[11px] font-medium">Cadastral Geometry Status</div>
                <div className="text-xs font-semibold text-emerald-400 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>{activeModalParcel.geometry_status}</span>
                </div>
                <FactBadge category="INFERENCE" text="DISHANK SSLR WGS84" />
              </div>
            </div>

            {/* Source Citations & Action Controls */}
            <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-white/10 text-xs">
              <div className="flex flex-wrap items-center gap-3">
                <span className="font-semibold text-slate-400 text-[11px]">Official Portal Citations:</span>
                {activeModalParcel.source_urls.bhoomi && (
                  <a
                    href={activeModalParcel.source_urls.bhoomi}
                    target="_blank"
                    rel="noreferrer"
                    className="text-emerald-400 hover:underline flex items-center gap-1 font-medium font-mono text-[11px]"
                  >
                    Bhoomi RTC Portal <ExternalLink className="w-3 h-3" />
                  </a>
                )}
                {activeModalParcel.source_urls.kaveri && (
                  <a
                    href={activeModalParcel.source_urls.kaveri}
                    target="_blank"
                    rel="noreferrer"
                    className="text-blue-400 hover:underline flex items-center gap-1 font-medium font-mono text-[11px]"
                  >
                    Kaveri 2.0 EC Portal <ExternalLink className="w-3 h-3" />
                  </a>
                )}
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleZoomToParcel(activeModalParcel)}
                  className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 text-xs font-semibold border border-emerald-500/30 transition-all"
                >
                  <Navigation className="w-3.5 h-3.5" />
                  <span>Zoom to Parcel</span>
                </button>

                {onDownloadKml && (
                  <button
                    onClick={() => onDownloadKml(activeModalParcel.parcel_id)}
                    className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg surface-card hover:bg-white/10 text-slate-300 text-xs font-mono border border-white/10 transition-colors"
                  >
                    <Download className="w-3.5 h-3.5 text-amber-400" />
                    <span>Download KML</span>
                  </button>
                )}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
