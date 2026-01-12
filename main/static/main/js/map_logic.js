// main/static/main/js/map_logic.js

/**
 * =================================================================================
 * USE CASE 1: DRIVER OVERVIEW MAP (for map_content.html)
 * 
 * - Shows one marker per DRIVER.
 * - Marker icon shows total/available trucks for that driver.
 * - Fetches initial data from a new /api/map-data/ endpoint.
 * - Gets real-time location updates for drivers via WebSocket.
 * - Popup shows list of all trucks for that driver.
 * =================================================================================
 */

// Global store for the driver overview map
let driverMarkers = {};

function createDriverMarkerIcon(driver) {
    const { total_trucks, available_trucks } = driver;
    let color, size = 35, content;
    const baseStyle = "border-radius: 50%; color: white; font-weight: bold; text-align: center; display: flex; align-items: center; justify-content: center; font-size: 14px; box-shadow: 0 0 8px rgba(0,0,0,0.6); border: 3px solid;";
    const colors = {
        green: { border: '#16A34A', bg: '#22C55E' },
        red: { border: '#DC2626', bg: '#F87171' }
    };

    if (available_trucks > 0) {
        color = colors.green;
        content = `<span>${total_trucks}/${available_trucks}</span>`;
    } else {
        color = colors.red;
        content = `<span>&#9201;</span>`; // Clock icon
    }

    const iconStyle = `${baseStyle} border-color: ${color.border}; background-color: ${color.bg}; width: ${size}px; height: ${size}px;`;
    const iconHtml = `<div style="${iconStyle}">${content}</div>`;

    return L.divIcon({ className: '', html: iconHtml, iconSize: [size, size], iconAnchor: [size / 2, size / 2] });
}

function createDriverClusterIcon(cluster) {
    const children = cluster.getAllChildMarkers();
    let totalTrucks = 0;
    let availableTrucks = 0;
    const baseStyle = "border-radius: 50%; color: white; font-weight: bold; text-align: center; display: flex; align-items: center; justify-content: center; font-size: 14px; box-shadow: 0 0 8px rgba(0,0,0,0.6); border: 3px solid;";
    const colors = { orange: { border: '#D97706', bg: '#FBBF24' }, red: { border: '#DC2626', bg: '#F87171' } };

    children.forEach(marker => {
        totalTrucks += marker.options.driverData.total_trucks || 0;
        availableTrucks += marker.options.driverData.available_trucks || 0;
    });

    let color, size = totalTrucks < 10 ? 45 : (totalTrucks < 100 ? 55 : 65), content;
    
    if (availableTrucks > 0) {
        color = colors.orange; // A cluster of multiple users is always orange if trucks are available
        content = `<span>${totalTrucks}/${availableTrucks}</span>`;
    } else {
        color = colors.red;
        content = `<span>&#9201;</span>`; // Clock icon
    }

    const iconStyle = `${baseStyle} border-color: ${color.border}; background-color: ${color.bg}; width: ${size}px; height: ${size}px;`;
    const iconHtml = `<div style="${iconStyle}">${content}</div>`;

    return L.divIcon({ html: iconHtml, className: '', iconSize: [size, size], iconAnchor: [size / 2, size / 2] });
}

function addOrUpdateDriverMarker(driverData, onMarkerClick, markerClusterGroup) {
    if (!driverData || !driverData.driver_id || !driverData.latitude || !driverData.longitude) return;

    const latLng = L.latLng(parseFloat(driverData.latitude), parseFloat(driverData.longitude));
    const existingMarker = driverMarkers[driverData.driver_id];

    if (existingMarker) {
        existingMarker.setLatLng(latLng);
        existingMarker.options.driverData = driverData; // Update data for popups
        existingMarker.setIcon(createDriverMarkerIcon(driverData));
    } else {
        const newMarker = L.marker(latLng, {
            icon: createDriverMarkerIcon(driverData),
            driverData: driverData
        });

        if (onMarkerClick) {
            newMarker.on('click', () => onMarkerClick(newMarker));
        }

        driverMarkers[driverData.driver_id] = newMarker;
        markerClusterGroup.addLayer(newMarker);
    }
}

function removeDriverMarker(driverId) {
    const marker = driverMarkers[driverId];
    if (marker) {
        markerClusterGroup.removeLayer(marker);
        delete driverMarkers[driverId];
    }
}

window.initializeDriverOverviewMap = function(mapId, initialDataUrl, onMarkerClick) {
    const mapElement = document.getElementById(mapId);
    if (!mapElement) return null;

    const map = L.map(mapId, { maxZoom: 19 }).setView([41.2995, 69.2401], 7);
    const markerClusterGroup = L.markerClusterGroup({
        iconCreateFunction: createDriverClusterIcon,
        maxZoom: 18
    });
    map.addLayer(markerClusterGroup);

    L.tileLayer('https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, Tiles by HOT'
    }).addTo(map);

    fetch(initialDataUrl)
        .then(response => {
            if (!response.ok) {
                // Log an error if the response is not successful (e.g., 403, 404, 500)
                console.error(`Error fetching map data: ${response.status} ${response.statusText}`);
                return Promise.reject('Failed to load map data.'); // Reject the promise
            }
            return response.json();
        })
        .then(allDrivers => {
            if (Array.isArray(allDrivers)) {
                allDrivers.forEach(driver => addOrUpdateDriverMarker(driver, onMarkerClick, markerClusterGroup));
            }
        })
        .catch(error => {
            console.error('Map initialization failed:', error);
            // Optionally, display a user-friendly message on the map
            const mapElement = document.getElementById(mapId);
            if (mapElement) {
                mapElement.innerHTML = '<div style="text-align: center; padding: 20px;">Xaritani yuklashda xatolik yuz berdi.</div>';
            }
        });
    
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/dashboard/map/`;
    const socket = new WebSocket(wsUrl);

    socket.onmessage = function(e) {
        const data = JSON.parse(e.data);
        if (data.type === 'driver_location_update') {
            const driverId = data.driver_id;
            const existingMarker = driverMarkers[driverId];
            if (existingMarker) {
                const latLng = L.latLng(parseFloat(data.latitude), parseFloat(data.longitude));
                existingMarker.setLatLng(latLng);
            }
        } else if (data.type === 'driver_offline') {
            const marker = driverMarkers[data.driver_id];
            if (marker) {
                markerClusterGroup.removeLayer(marker);
                delete driverMarkers[data.driver_id];
            }
        }
    };

    socket.onclose = function() { setTimeout(() => initializeDriverOverviewMap(mapId, initialDataUrl, onMarkerClick), 5000); };
    return map;
}


/**
 * =================================================================================
 * USE CASE 2: TRUCK SELECTION MAP (for shippers_content.html modal)
 * 
 * - Shows one marker per LOCATION where trucks are present.
 * - Marker icon shows total/available trucks at that location.
 * - Fetches data by polling /api/trucks/.
 * - Popup shows list of all trucks at that location with a "Select" button.
 * - This is the logic from the "backup bu oxirgisi oylanma!!😂" version.
 * =================================================================================
 */

window.initializeTruckSelectionMap = function(mapId, onMarkerClick) {
    const mapElement = document.getElementById(mapId);
    if (!mapElement) return null;

    const map = L.map(mapId, { maxZoom: 19 }).setView([41.2995, 69.2401], 7);
    const truckDataUrl = '/api/trucks/';
    
    const baseStyle = "border-radius: 50%; color: white; font-weight: bold; text-align: center; display: flex; align-items: center; justify-content: center; font-size: 14px; box-shadow: 0 0 8px rgba(0,0,0,0.6); border: 3px solid;";
    const colors = {
        green: { border: '#16A34A', bg: '#22C55E' },
        orange: { border: '#D97706', bg: '#FBBF24' },
        red: { border: '#DC2626', bg: '#F87171' }
    };

    L.tileLayer('https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, Tiles by HOT'
    }).addTo(map);

    const markers = L.markerClusterGroup({
        iconCreateFunction: function(cluster) {
            const children = cluster.getAllChildMarkers();
            const totalInCluster = children.reduce((sum, marker) => sum + (marker.options.total_trucks_count || 0), 0);
            const availableInCluster = children.reduce((sum, marker) => sum + (marker.options.available_trucks_count || 0), 0);

            let style, content, size;
            if (availableInCluster === 0) {
                style = `${baseStyle} border-color: ${colors.red.border}; background-color: ${colors.red.bg};`;
                content = `<span>${totalInCluster}</span>`;
                size = 40;
            } else {
                style = `${baseStyle} border-color: ${colors.orange.border}; background-color: ${colors.orange.bg};`;
                content = `<span>${availableInCluster}/${totalInCluster}</span>`;
                size = totalInCluster < 10 ? 45 : (totalInCluster < 100 ? 55 : 65);
            }
            
            const html = `<div style="${style} width: ${size}px; height: ${size}px;">${content}</div>`;
            return L.divIcon({ html: html, className: '', iconSize: [size, size], iconAnchor: [size / 2, size / 2] });
        }
    });
    map.addLayer(markers);

    function fetchTruckLocations() {
        fetch(truckDataUrl, { headers: {'X-CSRFToken': getCookie('csrftoken')} })
            .then(response => response.ok ? response.json() : Promise.reject('Error fetching trucks'))
            .then(allTrucks => {
                markers.clearLayers();
                
                const truckGroups = {};
                allTrucks.forEach(truck => {
                    if (truck.latitude && truck.longitude) {
                        const key = `${truck.latitude},${truck.longitude}`;
                        if (!truckGroups[key]) truckGroups[key] = [];
                        truckGroups[key].push(truck);
                    }
                });

                for (const key in truckGroups) {
                    const group = truckGroups[key];
                    const latLng = L.latLng(parseFloat(group[0].latitude), parseFloat(group[0].longitude));
                    
                    const availableCount = group.filter(t => t.is_active).length;
                    const totalCount = group.length;

                    let color = availableCount > 0 ? colors.green : colors.red;
                    const iconStyle = `${baseStyle} border-color: ${color.border}; background-color: ${color.bg};`;
                    const iconHtml = `<div style="${iconStyle} width: 35px; height: 35px;"><span>${totalCount}</span></div>`;

                    const marker = L.marker(latLng, { 
                        icon: L.divIcon({ className: '', html: iconHtml, iconSize: [35, 35], iconAnchor: [17, 17] }),
                        available_trucks_count: availableCount,
                        total_trucks_count: totalCount,
                        truck_group: group
                    });

                    if (onMarkerClick) {
                        marker.on('click', () => onMarkerClick(marker));
                    }
                    
                    markers.addLayer(marker);
                }
            });
    }

    fetchTruckLocations();
    // No polling for modal map, it's a one-time load.
    
    return map;
}

// Helper function to get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
