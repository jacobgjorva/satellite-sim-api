# Frontend WebSocket Integration Guide

## WebSocket Endpoint

**URL:** `ws://localhost:8000/ws/satellites/live/`

## Connection Flow

1. **Connect** - Frontend kobler til WebSocket
2. **Welcome Message** - Server sender velkomstmelding umiddelbart
3. **Satellite Updates** - Server sender satellittposisjoner kontinuerlig

## Message Formats

### 1. Connection Message (sent on connect)

```json
{
  "type": "connection",
  "message": "Connected to live satellite feed",
  "status": "connected"
}
```

### 2. Satellite Position Update

Hver satellitt sendes som en separat melding:

```json
{
  "name": "THOR 7",
  "norad": 40613,
  "lat": 0.1234,
  "lon": -1.2345,
  "alt": 35791.25
}
```

**Fields:**
- `name` (string): Satellite name (e.g., "THOR 5", "THOR 6", "THOR 7")
- `norad` (number): NORAD ID (unique identifier)
- `lat` (number): Latitude in degrees (-90 to 90)
- `lon` (number): Longitude in degrees (-180 to 180)
- `alt` (number): Altitude in kilometers above Earth's surface

## Tracked Satellites

- **THOR 5** (NORAD: 32487)
- **THOR 6** (NORAD: 36033)
- **THOR 7** (NORAD: 40613)

## Update Frequency

- Default: Every 60 seconds (1 minute)
- Each satellite position is sent as a separate message
- All three satellites are tracked in sequence

## JavaScript/TypeScript Example

### Vanilla JavaScript

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/satellites/live/');

// Store satellite positions
const satellites = new Map();

ws.onopen = () => {
  console.log('Connected to satellite feed');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  // Handle connection message
  if (data.type === 'connection') {
    console.log('Connection status:', data.status);
    return;
  }
  
  // Handle satellite position update
  if (data.norad) {
    // Store/update satellite position
    satellites.set(data.norad, {
      name: data.name,
      norad: data.norad,
      lat: data.lat,
      lon: data.lon,
      alt: data.alt,
      timestamp: new Date()
    });
    
    // Update visualization
    updateSatellitePosition(data);
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected from satellite feed');
};

function updateSatellitePosition(satellite) {
  // Your visualization logic here
  console.log(`Updated ${satellite.name}:`, {
    lat: satellite.lat,
    lon: satellite.lon,
    alt: satellite.alt
  });
}
```

### React Example

```jsx
import { useEffect, useState } from 'react';

function useSatelliteFeed() {
  const [satellites, setSatellites] = useState(new Map());
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/satellites/live/');

    ws.onopen = () => {
      setConnected(true);
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      if (data.type === 'connection') {
        return;
      }
      
      if (data.norad) {
        setSatellites(prev => {
          const updated = new Map(prev);
          updated.set(data.norad, {
            ...data,
            timestamp: new Date()
          });
          return updated;
        });
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      setConnected(false);
    };

    ws.onclose = () => {
      setConnected(false);
    };

    return () => {
      ws.close();
    };
  }, []);

  return { satellites, connected };
}

function SatelliteVisualization() {
  const { satellites, connected } = useSatelliteFeed();

  return (
    <div>
      <div>Status: {connected ? 'Connected' : 'Disconnected'}</div>
      {Array.from(satellites.values()).map(sat => (
        <div key={sat.norad}>
          <h3>{sat.name}</h3>
          <p>Lat: {sat.lat}, Lon: {sat.lon}, Alt: {sat.alt} km</p>
        </div>
      ))}
    </div>
  );
}
```

### TypeScript Types

```typescript
interface ConnectionMessage {
  type: 'connection';
  message: string;
  status: 'connected';
}

interface SatellitePosition {
  name: string;
  norad: number;
  lat: number;
  lon: number;
  alt: number;
}

type WebSocketMessage = ConnectionMessage | SatellitePosition;

// Usage
function isSatellitePosition(msg: WebSocketMessage): msg is SatellitePosition {
  return 'norad' in msg;
}
```

## Visualization Tips

### For 3D Globe Visualization

- Use `lat` and `lon` for positioning on the globe
- Use `alt` for height above surface
- Convert altitude to appropriate scale (e.g., divide by 1000 for visualization)

### Coordinate System

- **Latitude**: -90 (South Pole) to 90 (North Pole)
- **Longitude**: -180 (West) to 180 (East)
- **Altitude**: Kilometers above Earth's surface (typically ~35,786 km for geostationary)

### Update Handling

- Each message contains one satellite position
- Update your visualization immediately when a message arrives
- Consider interpolating between updates for smoother animation
- Store previous positions to show trajectory/path

## Error Handling

- WebSocket may disconnect - implement reconnection logic
- Handle JSON parsing errors
- Validate data before using (check for required fields)
- Handle network timeouts

## Reconnection Example

```javascript
let ws;
let reconnectTimeout;

function connect() {
  ws = new WebSocket('ws://localhost:8000/ws/satellites/live/');
  
  ws.onopen = () => {
    console.log('Connected');
    if (reconnectTimeout) {
      clearTimeout(reconnectTimeout);
      reconnectTimeout = null;
    }
  };
  
  ws.onclose = () => {
    console.log('Disconnected, reconnecting...');
    reconnectTimeout = setTimeout(connect, 3000);
  };
  
  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
  };
  
  ws.onmessage = (event) => {
    // Handle messages
    const data = JSON.parse(event.data);
    // ... your logic
  };
}

connect();
```

## Testing

You can test the WebSocket connection using `wscat`:

```bash
wscat -c ws://localhost:8000/ws/satellites/live/
```

## Production Considerations

- Change WebSocket URL to production domain
- Use `wss://` (secure WebSocket) in production
- Implement proper error handling and reconnection
- Consider rate limiting if updating visualization too frequently
- Cache satellite positions for offline/initial state

