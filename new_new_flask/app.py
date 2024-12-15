import pandas as pd
from flask import Flask, render_template, request, jsonify, send_from_directory

app = Flask(__name__)

# Path to the Excel file
excel_file = 'static/csv/2021-2022_O3&气象五参.xlsx'

# 进入页面路由
@app.route('/')
def welcome():
    print('welcome')
    return render_template('welcome.html')  # 显示进入界面

# 主界面路由
@app.route('/home')
def home():
    return render_template('index1.html')  # 跳转到主界面

# 臭氧浓度预测结果页面路由
@app.route('/page1')
def ozone_forecast():
    return render_template('page1.html')

# 臭氧浓度随时间变化展示
@app.route('/SHIJIAN_2022')
def SHIJIAN_2():
    return render_template('SHIJIAN_2022.html')

# page1中的QIWEN模块
@app.route('/QIWEN')
def QIWEN():
    return render_template('QIWEN.html')

# page1中的SHIDU模块
@app.route('/SHIDU')
def SHIDU():
    return render_template('SHIDU.html')

# page1中的YALI模块
@app.route('/YALI')
def YALI():
    return render_template('YALI.html')

# 气象参数页面路由
@app.route('/qixiang')
def qixiang_5():
    return render_template('qixiang.html')

# 风向页面路由图
@app.route('/FX')
def FX():
    return render_template('FX.html')

# 风向页面路由图
@app.route('/FX2')
def FX2():
    return render_template('FX2.html')

# 预测
@app.route('/predic')
def predition():
    return render_template('prediction.html')

# 预测
@app.route('/predic_beizhai')
def predition_beizhai():
    return render_template('predic_beizhai.html')

# 预测
@app.route('/predic_zhuhai')
def predition_zhuhai():
    return render_template('predic_zhuhai.html')

# 预测
@app.route('/predic_dengzhoulu')
def predition_dengzhoulu():
    return render_template('predic_dengzhoulu.html')

# 预测
@app.route('/predic_xingchenglu')
def predition_xingchenglu():
    return render_template('predic_xingcheng.html')

# 预测
@app.route('/predic_shangma')
def predition_shangma():
    return render_template('predic_shangma.html')

# 系统使用的监测规范说明
@app.route('/Regu')
def Regulation():
    return render_template('Regulation.html')

# 风场
@app.route('/FC')
def feng_chang():
    return send_from_directory('static/wind-js-leaflet/demo', 'FengChang.html')

@app.route('/get_ozone_data', methods=['POST'])
def get_ozone_data():
    data = request.get_json()  # 从前端获取 JSON 数据
    selected_date = data.get('selected_date')  # 前端传递的日期格式为 'Y-m-d'

    # print('Selected date:', selected_date)  # 打印接收到的日期

    # 读取 Excel 文件
    df1 = pd.read_excel(excel_file, sheet_name='2021')
    df2 = pd.read_excel(excel_file, sheet_name='2022')
    df = pd.concat([df1, df2], ignore_index=True)
    # 打印读取的数据
    # print('Excel DataFrame:', df.head())  # 打印 DataFrame 的前几行

    # 确保日期列是 datetime 格式，并提取日期部分
    df['C1705_DATETIME'] = pd.to_datetime(df['C1705_DATETIME'], format='%Y/%m/%d %H:%M:%S')

    # 只保留日期部分
    df['C1705_DATETIME'] = df['C1705_DATETIME'].dt.date

    # # 打印数据类型以确认修改
    # print('Data types in DataFrame:', df.dtypes)  # 打印 DataFrame 的数据类型

    # 对所有数值列进行插值填充
    df = df.interpolate(method='linear')  # 可以选择其他插值方法，如 'time', 'index' 等

    # 过滤选定日期的数据
    selected_date_df = df[df['C1705_DATETIME'] == pd.to_datetime(selected_date).date()]

    # print('Filtered DataFrame for selected date:', selected_date_df)  # 打印过滤后的 DataFrame

    # 只保留六个街道的数据
    streets = ['八大关街道', '兴城路街道', '登州路街道', '上马街道', '北宅街道', '珠海街道']
    selected_streets_df = selected_date_df[selected_date_df['C0007_PNAME'].isin(streets)]

    # print('Selected Streets DataFrame:', selected_streets_df)  # 打印六个街道的数据

    # 构造返回数据
    response_data = []
    for index, row in selected_streets_df.iterrows():
        response_data.append({
            'name': row['C0007_PNAME'],  # 街道名
            'coords': get_coordinates(row['C0007_PNAME']),  # 根据街道名获取坐标
            'ozone': row['O3VAL'],    # 臭氧浓度
            'all_times': row['C1705_DATETIME']

        })

    # 将数据返回给前端
    return jsonify(response_data)

# 定义获取街道坐标的函数
def get_coordinates(street_name):
    street_coords = {
        '八大关街道': [36.06, 120.35],
        '兴城路街道': [36.19, 120.39],
        '登州路街道': [36.08, 120.35],
        '上马街道': [36.28, 120.24],
        '北宅街道': [36.19, 120.52],
        '珠海街道': [35.8763, 119.9839]
    }
    return street_coords.get(street_name, [36.0671, 120.3826])  # 如果找不到，默认返回青岛市中心


@app.route('/get_correlation_data', methods=['GET'])
def get_correlation_data():
    # 读取 CSV 文件
    df = pd.read_csv('E:/python/.vscode/correlation_results.csv', index_col=0)

    # 将数据转化为 JSON 格式，便于前端使用
    data = df.to_dict(orient='index')
    # 格式化后返回
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True)
