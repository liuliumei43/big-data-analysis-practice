$(function () {
    // 初始化地图
    var map = L.map('map').setView([36.19, 120.39], 10); // 设置青岛的中心点和缩放级别

    // 添加地图图层（使用 OpenStreetMap）
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '© OpenStreetMap'
    }).addTo(map);

    // 更新地图的函数
    function updateMap(selectedDate) {
        console.log(selectedDate);
        fetch('/get_ozone_data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ selected_date: selectedDate })
        })
        .then(response => response.json())
        .then(data => {
            console.log('Ozone data:', data);  // 在控制台中打印从 Flask 获取的数据

            // 清空地图上的已有标记和圆圈
            map.eachLayer(function(layer) {
                if (layer instanceof L.Marker || layer instanceof L.Circle) {
                    map.removeLayer(layer);
                }
            });

            // 计算每个街道的臭氧浓度均值
            const streetAverages = {};

            data.forEach(function(entry) {
                const streetName = entry.name; // 读取街道名称
                const ozoneValue = entry.ozone; // 读取臭氧浓度值
                const coords = entry.coords; // 读取坐标

                // 初始化街道的数据数组
                if (!streetAverages[streetName]) {
                    streetAverages[streetName] = {
                        total: 0,
                        count: 0,
                        coords: coords // 保存街道的坐标
                    };
                }

                // 累加臭氧值和计数
                streetAverages[streetName].total += ozoneValue;
                streetAverages[streetName].count++;
            });

            // 更新地图上的标记和臭氧浓度信息
            for (const streetName in streetAverages) {
                const averageOzone = streetAverages[streetName].total / streetAverages[streetName].count; // 计算均值
                const streetCoords = streetAverages[streetName].coords;

                var streetMarker = L.marker(streetCoords).addTo(map)
                    .bindPopup(`${streetName}<br>臭氧浓度: ${averageOzone.toFixed(2)} µg/m³`);

                var color = getOzoneColor(averageOzone);

                // 添加圆圈
                L.circle(streetCoords, {
                    color: color,
                    fillColor: color,
                    fillOpacity: 0.3, // 设置较低的填充透明度以减少覆盖
                    radius: 2000
                }).addTo(map);
            }
        })
        .catch(error => {
            console.error('Error fetching ozone data:', error);
        });
    }

    // 根据臭氧浓度返回颜色
    function getOzoneColor(ozone) {
        if (ozone <= 15) {
            return 'rgba(0, 128, 0, 0.75)'; // 低浓度，半透明绿色
        } else if (ozone <= 50) {
            return 'rgba(255, 255, 0, 0.75)'; // 中等浓度，半透明黄色
        } else {
            return 'rgba(255, 0, 0, 0.75)'; // 高浓度，半透明红色
        }
    }

    // 初始化 flatpickr 日期选择器
    flatpickr("#date", { // 确保这里的选择器是正确的
        dateFormat: "Y-m-d",
        defaultDate: "2021-01-01",
        onChange: function(selectedDates, dateStr, instance) {
            console.log("Selected date: ", dateStr);
            updateMap(dateStr); // 当日期改变时调用 updateMap 函数
        }
    });
    window.updateMap = updateMap; // 确保 updateMap 函数在全局作用域中
});
