"use client";

export interface CityCoordinates {
  latitude: number;
  longitude: number;
  label: string;
}

const CITY_COORDINATES: Record<string, CityCoordinates> = {
  mumbai: { latitude: 19.076, longitude: 72.8777, label: "Mumbai" },
  pune: { latitude: 18.5204, longitude: 73.8567, label: "Pune" },
  nashik: { latitude: 19.9975, longitude: 73.7898, label: "Nashik" },
};

export function getPresetCityCoordinates(city: string): CityCoordinates | null {
  return CITY_COORDINATES[city.trim().toLowerCase()] ?? null;
}

export async function resolveCityCoordinates(city: string): Promise<CityCoordinates | null> {
  const preset = getPresetCityCoordinates(city);
  if (preset) {
    return preset;
  }

  const response = await fetch(
    `https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&q=${encodeURIComponent(city)}`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch coordinates");
  }

  const data = (await response.json()) as Array<{
    lat: string;
    lon: string;
    display_name: string;
  }>;

  if (!data.length) {
    return null;
  }

  return {
    latitude: Number(data[0].lat),
    longitude: Number(data[0].lon),
    label: data[0].display_name.split(",")[0] || city,
  };
}

export function buildMapEmbedUrl(latitude: number, longitude: number, zoomDelta = 0.18): string {
  const minLon = longitude - zoomDelta;
  const maxLon = longitude + zoomDelta;
  const minLat = latitude - zoomDelta;
  const maxLat = latitude + zoomDelta;

  return `https://www.openstreetmap.org/export/embed.html?bbox=${minLon}%2C${minLat}%2C${maxLon}%2C${maxLat}&layer=mapnik&marker=${latitude}%2C${longitude}`;
}
