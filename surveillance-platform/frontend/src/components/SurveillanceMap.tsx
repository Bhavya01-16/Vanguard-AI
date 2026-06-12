import React, { useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix for default Leaflet markers in React
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Custom inline SVG camera icon that responds to CSS styling and works offline
const cameraIcon = L.divIcon({
  html: `
    <div class="map-camera-marker">
      <svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path>
        <circle cx="12" cy="13" r="4"></circle>
      </svg>
    </div>
  `,
  className: 'custom-camera-icon',
  iconSize: [36, 36],
  iconAnchor: [18, 18],
  popupAnchor: [0, -18],
});

interface Location {
  camera_id: string;
  camera_name: string;
  latitude: number;
  longitude: number;
  start_time: string;
  end_time: string;
}

interface MapProps {
  cameras: any[];
  personPath: Location[];
  theme: 'dark' | 'light';
}

// Component to dynamically fit bounds to the path
const FitBounds = ({ path }: { path: Location[] }) => {
  const map = useMap();
  useEffect(() => {
    if (path.length > 0) {
      const bounds = L.latLngBounds(path.map(p => [p.latitude, p.longitude]));
      map.fitBounds(bounds, { padding: [50, 50] });
    }
  }, [path, map]);
  return null;
};

const SurveillanceMap: React.FC<MapProps> = ({ cameras, personPath, theme }) => {
  const defaultCenter: [number, number] = [40.7128, -74.0060]; // NYC as default
  
  const pathPositions: [number, number][] = personPath.map(p => [p.latitude, p.longitude]);

  // Dynamically select map tiles based on selected theme
  const tileLayerUrl = theme === 'light'
    ? 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png' // Light Voyager
    : 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'; // Dark Matter

  return (
    <div className="map-container">
      <MapContainer center={defaultCenter} zoom={13} style={{ height: '100%', width: '100%' }}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
          url={tileLayerUrl}
        />
        
        {cameras.map((cam) => (
          <Marker 
            key={cam.camera_id} 
            position={[cam.latitude, cam.longitude]} 
            icon={cameraIcon}
          >
            <Popup>
              <div style={{ fontFamily: 'Inter, sans-serif' }}>
                <strong style={{ fontSize: '0.9rem', color: '#1e293b' }}>{cam.camera_name}</strong><br/>
                <span style={{ fontSize: '0.8rem', color: '#64748b' }}>ID: {cam.camera_id}</span><br/>
                <span style={{ fontSize: '0.8rem', color: '#64748b' }}>Location: {cam.location || 'N/A'}</span>
              </div>
            </Popup>
          </Marker>
        ))}

        {pathPositions.length > 0 && (
          <Polyline 
            positions={pathPositions} 
            color={theme === 'light' ? '#7c3aed' : '#38bdf8'} // Violet in light mode, Sky-blue in dark mode
            weight={4}
            opacity={0.85}
            dashArray="8, 8"
          />
        )}
        
        <FitBounds path={personPath} />
      </MapContainer>
    </div>
  );
};

export default SurveillanceMap;
