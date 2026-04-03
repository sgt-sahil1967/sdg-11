"use client";

import { useEffect, useState } from "react";
import { buildMapEmbedUrl, resolveCityCoordinates } from "./cityCoordinates";

interface Mapbox3DMapProps {
  city: string;
  mapboxToken: string;
  mapStyle: string;
  animate?: boolean;
}

const DEFAULT_INDIA_EMBED =
  "https://www.openstreetmap.org/export/embed.html?bbox=67.0%2C6.0%2C89.0%2C28.8&layer=mapnik";

export default function Mapbox3DMap({ city }: Mapbox3DMapProps) {
  const [embedUrl, setEmbedUrl] = useState(DEFAULT_INDIA_EMBED);
  const [mapLabel, setMapLabel] = useState("India Overview");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let ignore = false;

    const updateMap = async () => {
      if (!city) {
        setEmbedUrl(DEFAULT_INDIA_EMBED);
        setMapLabel("India Overview");
        setError(null);
        return;
      }

      try {
        const coordinates = await resolveCityCoordinates(city);

        if (ignore) {
          return;
        }

        if (!coordinates) {
          setError(`Could not find ${city}`);
          return;
        }

        setEmbedUrl(buildMapEmbedUrl(coordinates.latitude, coordinates.longitude, 0.22));
        setMapLabel(coordinates.label);
        setError(null);
      } catch {
        if (!ignore) {
          setError(`Unable to load map for ${city}`);
        }
      }
    };

    updateMap();

    return () => {
      ignore = true;
    };
  }, [city]);

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        position: "relative",
        overflow: "hidden",
        background:
          "radial-gradient(circle at 20% 20%, rgba(255,215,0,0.16), transparent 28%), radial-gradient(circle at 80% 30%, rgba(144,202,249,0.18), transparent 30%), linear-gradient(180deg, #09203f 0%, #1f3a5f 48%, #284b63 100%)",
      }}
    >
      <iframe
        src={embedUrl}
        title={`${mapLabel} map`}
        style={{
          width: "100%",
          height: "100%",
          border: "none",
          opacity: 0.88,
          filter: "saturate(1.05) contrast(1.02)",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 24,
          left: 24,
          padding: "0.85rem 1rem",
          borderRadius: 16,
          background: "rgba(7, 20, 40, 0.62)",
          color: "#f5f8ff",
          border: "1px solid rgba(255,255,255,0.18)",
          boxShadow: "0 12px 32px rgba(0,0,0,0.22)",
          backdropFilter: "blur(10px)",
          WebkitBackdropFilter: "blur(10px)",
          maxWidth: 340,
        }}
      >
        <div style={{ fontSize: "0.72rem", letterSpacing: "0.18em", textTransform: "uppercase", opacity: 0.78 }}>
          Live Map
        </div>
        <div style={{ marginTop: 6, fontSize: "1.05rem", fontWeight: 700 }}>{city ? mapLabel : "Suggested cities: Mumbai, Pune, Nashik"}</div>
        <div style={{ marginTop: 6, fontSize: "0.86rem", lineHeight: 1.5, opacity: 0.88 }}>
          {error ?? (city ? "Centered map view loaded successfully." : "Search for a city to focus the map, or try Mumbai, Pune, or Nashik.")}
        </div>
      </div>
    </div>
  );
}
