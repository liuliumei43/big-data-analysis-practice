$(function () {
    // 初始化地图
    var map = L.map('map').setView([36.19, 120.39], 11.3); // 设置青岛的中心点和缩放级别

    // 添加地图图层（使用 OpenStreetMap）
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '© OpenStreetMap'
    }).addTo(map);

    // 在地图上添加青岛市中心标记
    var marker = L.marker([36.0671, 120.3826]).addTo(map)
        .bindPopup('青岛市中心')
        .openPopup();

    // 添加多个街道的标记，包含臭氧浓度数据
    var streets = [
        { name: '八大关街道', coords: [36.06, 120.35], ozone: 50 },
        { name: '兴城路街道', coords: [36.19, 120.39], ozone: 55 },
        { name: '登州路街道', coords: [36.08, 120.35], ozone: 45 },
        { name: '上马街道', coords: [36.28, 120.24], ozone: 60 },
        { name: '北宅街道', coords: [36.19, 120.52], ozone: 52 },
        { name: '海尔路街道', coords: [36.12, 120.38], ozone: 58 }
    ];

    streets.forEach(function (street) {
        // 添加街道标记
        var streetMarker = L.marker(street.coords).addTo(map)
            .bindPopup(`${street.name}<br>臭氧浓度: ${street.ozone} µg/m³`);

        // 根据臭氧浓度设置颜色和透明度
        var color = getOzoneColor(street.ozone);

        // 添加圆圈
        L.circle(street.coords, {
            color: color,
            fillColor: color,
            fillOpacity: 0.4,
            radius: 2000 // 设置圆圈半径（单位：米）
        }).addTo(map);

        // 检查臭氧浓度是否超过阈值并添加预警
        if (street.ozone > 55) { // 设置阈值，例如 55 µg/m³
            // 使用动态生成的红色圆点作为警告图标
            L.marker(street.coords, { icon: createRedMarkerIcon() }).addTo(map)
                .bindPopup(`警告: ${street.name}<br>臭氧浓度过高: ${street.ozone} µg/m³`)
                .openPopup();
        }
    });

    // 监听窗口 resize 事件
    window.addEventListener("resize", function () {
        map.invalidateSize();
    });
});

// 根据臭氧浓度返回颜色
function getOzoneColor(ozone) {
    if (ozone <= 50) {
        return 'green'; // 低浓度
    } else if (ozone <= 100) {
        return 'yellow'; // 中等浓度
    } else {
        return 'red'; // 高浓度
    }
}

// 创建红色标记图标（使用 Canvas）
function createRedMarkerIcon() {
    var canvas = document.createElement('canvas');
    var context = canvas.getContext('2d');
    var radius = 6; // 图标半径

    canvas.width = radius * 2;
    canvas.height = radius * 2;

    // 绘制红色圆圈
    context.beginPath();
    context.arc(radius, radius, radius, 0, Math.PI * 2, false);
    context.fillStyle = 'red';
    context.fill();
    context.closePath();

    return L.icon({
        iconUrl: canvas.toDataURL(), // 使用生成的 Canvas 图像
        iconSize: [radius * 2, radius * 2], // 图标大小
        iconAnchor: [radius, radius] // 锚点位置
    });
}
