// main/static/main/js/map_logic.js

function initializeClusteredMap(mapId, truckDataUrl, onMarkerClick) {
    const mapElement = document.getElementById(mapId);
    if (!mapElement) return;

    let map = L.map(mapId).setView([41.2995, 69.2401], 7);
    let markers;
    
    const baseStyle = "border-radius: 50%; color: white; font-weight: bold; text-align: center; display: flex; align-items: center; justify-content: center; font-size: 14px; box-shadow: 0 0 8px rgba(0,0,0,0.6);";
    const colors = {
        green: { border: '#16A34A', bg: '#22C55E' },
        orange: { border: '#FF8C00', bg: '#FFA07A' },
        red: { border: '#DC2626', bg: '#F87171' }
    };

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    markers = L.markerClusterGroup({
        iconCreateFunction: function(cluster) {
            const children = cluster.getAllChildMarkers();
            const totalInCluster = children.reduce((sum, marker) => sum + (marker.options.total_trucks_count || 0), 0);
            const availableInCluster = children.reduce((sum, marker) => sum + (marker.options.available_trucks_count || 0), 0);

            let style, content, size;

            if (availableInCluster === 0) {
                style = `${baseStyle} border-color: ${colors.red.border}; background-color: ${colors.red.bg};`;
                content = `<span>&#9201;</span>`;
                size = 40;
            } else {
                style = `${baseStyle} border-color: ${colors.orange.border}; background-color: ${colors.orange.bg};`;
                content = `<span>${totalInCluster}/${availableInCluster}</span>`;
                size = totalInCluster < 10 ? 45 : (totalInCluster < 100 ? 55 : 65);
            }
            
            const html = `<div style="${style} width: ${size}px; height: ${size}px;">${content}</div>`;
            
            return new L.DivIcon({
                html: html,
                className: '',
                iconSize: [size, size],
                iconAnchor: [size / 2, size / 2]
            });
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
                        if (!truckGroups[key]) {
                            truckGroups[key] = [];
                        }
                        truckGroups[key].push(truck);
                    }
                });

                for (const key in truckGroups) {
                    const group = truckGroups[key];
                    const latLng = L.latLng(parseFloat(group[0].latitude), parseFloat(group[0].longitude));
                    
                    const availableCount = group.filter(t => t.is_active).length;
                    const totalCount = group.length;
                    const uniqueDrivers = new Set(group.map(truck => truck.driver_profile_id));
                    const driverCount = uniqueDrivers.size;

                    let color, content;

                    if (driverCount === 1 && availableCount > 0) {
                        color = colors.green;
                        content = `<span>${totalCount}/${availableCount}</span>`;
                    } else if (availableCount === 0) {
                        color = colors.red;
                        content = `<span>${totalCount}/${availableCount}</span>`;
                    } else { // driverCount >= 2
                        color = colors.orange;
                        content = `<span>${totalCount}/${availableCount}</span>`;
                    }

                    const iconStyle = `${baseStyle} border-color: ${color.border}; background-color: ${color.bg};`;
                    const iconHtml = `<div style="${iconStyle} width: 35px; height: 35px;">${content}</div>`;

                    const singleIcon = L.divIcon({
                        className: '',
                        html: iconHtml,
                        iconSize: [35, 35],
                        iconAnchor: [17, 17]
                    });

                    const marker = L.marker(latLng, { 
                        icon: singleIcon,
                        available_trucks_count: availableCount,
                        total_trucks_count: totalCount,
                        // Pass group data to the marker for the callback
                        truck_group: group
                    });

                    // Use the provided callback for click events
                    if (onMarkerClick) {
                        onMarkerClick(marker);
                    }
                    
                    markers.addLayer(marker);
                }
            })
            .catch(error => console.error(`Error fetching truck locations for map ${mapId}:`, error));
    }

    // Initial fetch and periodic refresh
    fetchTruckLocations();
    setInterval(fetchTruckLocations, 15000); // Refresh every 15 seconds

    // Return map instance for further manipulations if needed (like invalidateSize)
    return map;
}

// Helper function to get CSRF token, as it's used in fetch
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
