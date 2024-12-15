// 获取侧边栏和主内容区域
const sidebar = document.getElementById('sidebar');
const mainCenter = document.getElementById('mainCenter');
const toggleSidebarButton = document.getElementById('toggleSidebar');
const backgroundDiv = document.querySelector('.background'); // 获取背景动画元素

// 初始化状态
let sidebarVisible = true;

toggleSidebarButton.onclick = function() {
    if (sidebarVisible) {
        sidebar.style.transform = 'translateX(-100%)'; // 隐藏侧边栏
        mainCenter.style.width = 'calc(50% + 230px)'; // 扩展到右侧
        mainCenter.style.marginLeft = '0'; // 移动内容区域到最左侧
        toggleSidebarButton.innerText = '显示侧边栏'; // 更改按钮文字
        backgroundDiv.style.left = '-250px';  // 当侧边栏隐藏时，加载动画向左偏移更多
    } else {
        sidebar.style.transform = 'translateX(0)'; // 显示侧边栏
        mainCenter.style.width = 'calc(66.5% - 270px)'; // 恢复原始宽度
        mainCenter.style.marginLeft = '220px'; // 恢复内容区域的左边距
        toggleSidebarButton.innerText = '隐藏侧边栏'; // 更改按钮文字
        backgroundDiv.style.left = '-90px';  // 恢复加载动画的原始位置
    }
    sidebarVisible = !sidebarVisible; // 切换状态

    // 调整地图大小
    setTimeout(() => {
        map.invalidateSize(); // 确保地图在容器大小变化后重新渲染
    }, 300); // 设置一个延迟，等待动画完成
};
