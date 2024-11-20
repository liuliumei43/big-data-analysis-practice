// const express = require('express');
// const fs = require('fs');
// const csv = require('csv-parser');
//
// const app = express();
// const PORT = 3000;
//
// // 用于存储CSV数据的内存结构
// const ozoneData = {};
//
// // 读取CSV文件并解析数据
// fs.createReadStream('C:/Users/99352/Desktop/大三上/大数据分析实践/finalproject/data/2021-2022_O3&气象五参.xlsx')
//     .pipe(csv())
//     .on('data', (row) => {
//         const date = row.date; // 假设CSV中有一个'date'字段
//         const street = row.street; // 假设CSV中有一个'street'字段
//         const ozone = parseFloat(row.ozone); // 假设CSV中有一个'ozone'字段
//
//         // 将数据按日期和街道组织
//         if (!ozoneData[date]) {
//             ozoneData[date] = [];
//         }
//         ozoneData[date].push({ street, ozone });
//     })
//     .on('end', () => {
//         console.log('CSV file successfully processed');
//     });
//
// // 提供API接口
// app.get('/api/ozone_data/:date', (req, res) => {
//     const date = req.params.date;
//     if (ozoneData[date]) {
//         res.json(ozoneData[date]);
//     } else {
//         res.status(404).send('数据未找到');
//     }
// });
//
// // 启动服务器
// app.listen(PORT, () => {
//     console.log(`Server running at http://localhost:${PORT}`);
// });
