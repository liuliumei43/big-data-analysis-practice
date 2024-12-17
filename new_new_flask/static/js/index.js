$(function () {
    // Initialize map
    var map = L.map('map').setView([36.19, 120.39], 10); // Set Qingdao center point and zoom level

    // Add map layer (using OpenStreetMap)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '© OpenStreetMap'
    }).addTo(map);

    // Store markers for streets to access later for automatic click
    var streetMarkers = {};

    // Update the map function
function updateMap(selectedDate) {
    console.log(selectedDate);

    // Check if the selected date is 2021/01/01, if so, load data from the JSON file
    if (selectedDate === "2021/01/01") {
        fetch('static/geojson/filtered_data.json')  // Update the path to the location of the JSON file
            .then(response => response.json())
            .then(data => {
                console.log('Loaded data from JSON file for 2021/01/01:', data);
                updateMapWithData(data, selectedDate);
            })
            .catch(error => {
                console.error('Error fetching ozone data from JSON file:', error);
            });
    } else {
        // For other dates, continue using fetch to get the data from the server
        fetch('/get_ozone_data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ selected_date: selectedDate })
        })
        .then(response => response.json())
        .then(data => {
            console.log('Ozone data fetched:', data);
            updateMapWithData(data, selectedDate);
        })
        .catch(error => {
            console.error('Error fetching ozone data:', error);
        });
    }
}

// Function to update the map with the fetched or loaded data
function updateMapWithData(data, selectedDate) {
    // Clear existing markers and circles on the map
    map.eachLayer(function(layer) {
        if (layer instanceof L.Marker || layer instanceof L.Circle) {
            map.removeLayer(layer);
        }
    });

    console.log('Data to update map with:', data);

    // Calculate average ozone concentrations for each street
    const streetAverages = {};
    const streetData = [];

    data.forEach(function(entry) {
        const streetName = entry.name; // Get street name
        const ozoneValue = entry.ozone; // Get ozone concentration
        const coords = entry.coords; // Get coordinates

        if (!streetAverages[streetName]) {
            streetAverages[streetName] = {
                total: 0,
                count: 0,
                coords: coords // Save street coordinates
            };
            streetData[streetName] = [];
        }
        streetData[streetName].push(ozoneValue);
        streetAverages[streetName].total += ozoneValue;
        streetAverages[streetName].count++;
    });

    for (const streetName in streetAverages) {
        const averageOzone = streetAverages[streetName].total / streetAverages[streetName].count; // Calculate average ozone concentration
        const streetCoords = streetAverages[streetName].coords;

        // Create marker for street
        var streetMarker = L.marker(streetCoords).addTo(map)
            .bindPopup(`${streetName}<br>Ozone concentration: ${averageOzone.toFixed(2)} µg/m³`);

        // Store the marker for later access
        streetMarkers[streetName] = streetMarker;

        // Click marker to update the right sidebar
        streetMarker.on('click', function() {
            console.log('Marker clicked:', streetName);
            updateSidebar(streetName, streetData[streetName], selectedDate);  // Update right sidebar with selected street data
        });

        var color = getOzoneColor(averageOzone);

        L.circle(streetCoords, {
            color: color,
            fillColor: color,
            fillOpacity: 0.3, // Lower opacity for fill color
            radius: 2000
        }).addTo(map);
    }

    // Automatically trigger click event if default date is selected
    if (selectedDate === "2021/01/01") {
        // Trigger click event on the "北宅街道" marker
        if (streetMarkers['北宅街道']) {
            streetMarkers['北宅街道'].fire('click');
        }
    }
}


    function updateSidebar(streetName, ozoneData, selectdata) {
        console.log('Updating sidebar with:', streetName, ozoneData); // Debugging

        const sidebar = document.querySelector('.right_1'); // 选择右侧边栏的 div

        if (!ozoneData || ozoneData.length === 0) {
            sidebar.innerHTML = `
                <h5 style="color: white; font-size: 24px; line-height: 1.6;">该街道没有臭氧数据。</h5>
            `;
            return;
        }

        sidebar.innerHTML = `
            <div class="main_title" style="width: 100%; display: flex; align-items: center; justify-content: center; flex-direction: column; margin-top: -70px; color: white; padding-left: 0px;">
                <img src="static/pictures/t_4.png" alt="" style="margin-right: 12px;">
                <span style="font-size: 21px;">当前天气情况</span>
            </div>

            <div class="sidebar-content" style="margin-top: 2px; color: white; font-size: 20px; line-height: 1.6; overflow-y: scroll; position: relative; max-height: 400px; padding-right: 10px;">
                <h5 style="font-size: 20px; line-height: 1.6; position: sticky; top: 0; background-color: #92B6D5; padding: 5px 0; margin: 0; z-index: 10; text-align: center;">
                    ${streetName} - 臭氧浓度
                </h5>
                <ul style="list-style-type: none; padding: 0;">
                    ${ozoneData.map((value, index) => {
                        // Determine the pollution level based on the value
                        let pollutionLevel = '';
                        let color = '';
            
                        if (value <= 160) {
                            pollutionLevel = '优';
                            color = '#4CAF50'; // Green
                        } else if (value <= 200) {
                            pollutionLevel = '良';
                            color = '#8BC34A'; // Light green
                        } else if (value <= 300) {
                            pollutionLevel = '轻度污染';
                            color = '#FFEB3B'; // Yellow
                        } else {
                            pollutionLevel = '重度污染';
                            color = '#F44336'; // Red
                        }
            
                        // Return the list item with the pollution level and color rectangle
                        return `
                            <li style="font-size: 20px; line-height: 1.8; margin-bottom: 12px; display: flex; justify-content: space-between;">
                                ${index + 1}:00  ${value} µg/m³ 
                                <div style="background-color: ${color}; color: white; padding: 2px 8px; border-radius: 5px; font-weight: bold; margin-left: 10px;">
                                    ${pollutionLevel}
                                </div>
                            </li>`;
                    }).join('')}
                </ul>
            </div>

        `;

        // 设置滚动样式
        const sidebarContent = sidebar.querySelector('.sidebar-content');
        sidebarContent.style.overflowY = 'scroll';    // 启用滚动
        sidebarContent.style.maxHeight = '700px';     // 限制最大高度
        sidebarContent.style.paddingRight = '10px';   // 右边距

        // 这里直接在 JS 中设置滚动条隐藏样式
        sidebarContent.style.scrollbarWidth = 'none'; // Firefox
        sidebarContent.style.msOverflowStyle = 'none'; // IE
        sidebarContent.style.webkitOverflowScrolling = 'touch'; // iOS
    }

    // Get the color based on ozone concentration
    function getOzoneColor(ozone) {
        if (ozone <= 160) {
            return 'rgba(76, 175, 80, 1)'; // 优 green
        } else if (ozone <= 200) {
            return 'rgba(139, 195, 74, 1)'; // 良 Light green
        } else if (ozone <= 300) {
            return 'rgba(255, 235, 59, 1)'; // 轻度污染 Yellow
        } else {
            return 'rgba(244, 67, 54, 1)'  // 重度污染 Red
        }

    }

    // Initialize flatpickr date picker
    flatpickr("#date", {
        dateFormat: "Y-m-d",
        defaultDate: "2021-01-01",
        onChange: function(selectedDates, dateStr, instance) {
            console.log("Selected date: ", dateStr);
            updateMap(dateStr); // Call updateMap when date changes
        }
    });

    // Make updateMap function globally accessible
    window.updateMap = updateMap;
});
