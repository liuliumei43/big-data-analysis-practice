$(function () {
    // 初始化地图
    var map = L.map('map').setView([36.19, 120.39], 11.3); // 设置青岛的中心点和缩放级别

    // 添加地图图层（使用 OpenStreetMap）
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '© OpenStreetMap'
    }).addTo(map);

    // 在地图上添加标记
    var marker = L.marker([36.0671, 120.3826]).addTo(map)
        .bindPopup('青岛市中心')
        .openPopup();

    // 添加多个街道的标记
    var streets = [
        {name: '八大关街道', coords: [36.06, 120.35]},
        {name: '兴城路街道', coords: [36.19, 120.39]},
        {name: '登州路街道', coords: [36.08, 120.35]},
        {name: '上马街道', coords: [36.28, 120.24]},
        {name: '北宅街道', coords: [36.19, 120.52]}
    ];

    streets.forEach(function(street) {
        L.marker(street.coords).addTo(map)
            .bindPopup(street.name);
    });

    // 监听窗口 resize 事件
    window.addEventListener("resize", function () {
        map.invalidateSize();
    });
});

