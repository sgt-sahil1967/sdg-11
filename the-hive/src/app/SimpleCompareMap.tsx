"use client";
import { useState, useEffect } from 'react';
import { buildMapEmbedUrl, getPresetCityCoordinates, resolveCityCoordinates } from "./cityCoordinates";

interface SimpleCompareMapProps {
  city: string;
  mapboxToken: string;
  onMapLoad?: () => void;
}

export default function SimpleCompareMap({ city, mapboxToken, onMapLoad }: SimpleCompareMapProps) {
  const [coordinates, setCoordinates] = useState<{ longitude: number; latitude: number } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCity, setShowCity] = useState(false);

  useEffect(() => {
    if (!city) return;

    const getCoordinates = async () => {
      try {
        setLoading(true);
        setError(null);
        
        const data = await resolveCityCoordinates(city);

        if (data) {
          const { longitude, latitude } = data;
          setCoordinates({ longitude, latitude });
        } else {
          setError('City not found');
        }
      } catch (err) {
        setError('Error getting coordinates');
        console.error('Error:', err);
      } finally {
        setLoading(false);
      }
    };

    getCoordinates();
  }, [city, mapboxToken]);

  useEffect(() => {
    if (coordinates && onMapLoad) {
      onMapLoad();
    }
  }, [coordinates, onMapLoad]);

  const handleShowCity = () => {
    setShowCity(true);
  };

  if (loading) {
    return (
      <div style={{
        height: '400px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'rgba(255,255,255,0.1)',
        borderRadius: '12px',
        border: '1px solid rgba(255,255,255,0.2)'
      }}>
        <div style={{ textAlign: 'center', color: '#1a237e' }}>
          <div className="loader" style={{ margin: '0 auto 1rem', width: 32, height: 32 }} />
          <p>Loading climate zones map for {city}...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{
        height: '400px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'rgba(255,255,255,0.1)',
        borderRadius: '12px',
        border: '1px solid rgba(255,255,255,0.2)',
        color: '#d32f2f'
      }}>
        <div style={{ textAlign: 'center' }}>
          <p>Error loading climate zones map: {error}</p>
        </div>
      </div>
    );
  }

  if (!coordinates) {
    return null;
  }

  const presetCity = getPresetCityCoordinates(city);
  const currentUrl = showCity
    ? buildMapEmbedUrl(coordinates.latitude, coordinates.longitude, 0.22)
    : "https://www.openstreetmap.org/export/embed.html?bbox=67.0%2C6.0%2C89.0%2C28.8&layer=mapnik";
  const comparisonInsight = presetCity
    ? `Resilience comparison for ${presetCity.label}: this view helps discuss where transport, flood, and public-space investments should be prioritized.`
    : `Comparison view for ${city}: use this map to compare where adaptation and mobility investments matter most.`;

  return (
    <div style={{
      height: '100%',
      borderRadius: '12px',
      overflow: 'hidden',
      border: '1px solid rgba(255,255,255,0.2)',
      background: 'rgba(255,255,255,0.05)',
      position: 'relative'
    }}>
      <iframe
        src={currentUrl}
        style={{
          width: '100%',
          height: '100%',
          border: 'none',
          borderRadius: '12px'
        }}
        title="Climate Zones Map - 3°C Warming Scenario"
        allow="geolocation"
      />
      <div
        style={{
          position: 'absolute',
          left: '20px',
          bottom: '20px',
          maxWidth: '440px',
          padding: '14px 16px',
          borderRadius: '14px',
          background: 'rgba(120, 76, 10, 0.8)',
          border: '1px solid rgba(255,255,255,0.18)',
          color: '#fffaf0',
          backdropFilter: 'blur(10px)',
          WebkitBackdropFilter: 'blur(10px)',
          boxShadow: '0 12px 30px rgba(0,0,0,0.25)',
          zIndex: 10
        }}
      >
        <div style={{ fontSize: '0.72rem', letterSpacing: '0.16em', textTransform: 'uppercase', opacity: 0.8 }}>
          Resilience Comparison Layer
        </div>
        <div style={{ marginTop: '6px', fontWeight: 700, fontSize: '0.98rem' }}>
          {showCity ? `Focused on ${city}` : 'India-wide resilience context'}
        </div>
        <div style={{ marginTop: '6px', fontSize: '0.85rem', lineHeight: 1.5, opacity: 0.92 }}>
          {comparisonInsight}
        </div>
      </div>
      {!showCity && coordinates && (
        <button
          onClick={handleShowCity}
          style={{
            position: 'absolute',
            top: '20px',
            right: '20px',
            background: 'rgba(255, 152, 0, 0.9)',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            padding: '12px 16px',
            fontSize: '14px',
            fontWeight: '600',
            cursor: 'pointer',
            boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
            zIndex: 10,
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            transition: 'all 0.3s ease'
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.background = 'rgba(255, 152, 0, 1)';
            e.currentTarget.style.transform = 'translateY(-2px)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.background = 'rgba(255, 152, 0, 0.9)';
            e.currentTarget.style.transform = 'translateY(0)';
          }}
        >
          🎯 Show {city}
        </button>
      )}
    </div>
  );
} 
