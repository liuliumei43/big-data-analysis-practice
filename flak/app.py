import pandas as pd
import websockets
import json
import hmac
import base64
import datetime
import hashlib
from urllib.parse import urlparse
import asyncio
from flask import Flask, render_template, request, jsonify, send_from_directory
import ssl
import websocket
import _thread as thread
from datetime import datetime
from time import mktime
from wsgiref.handlers import format_date_time
from urllib.parse import urlparse, urlencode

app = Flask(__name__)

# Path to the Excel file
excel_file = 'static/csv/2021-2022_O3&气象五参.xlsx'

# 配置讯飞星火API参数
appid = "44bd03ac"
api_key = "cfb59d44e72e4464073b20aab1b58a82"
api_secret = "ODM2ZDc2MzJmM2Q0YWY4MDI4MzFkOTBh"
domain = "generalv2"  # 使用的领域
Spark_url = "wss://spark-api.xf-yun.com/v3.5/chat"  # v3.5版本

# 进入页面路由
@app.route('/')
def welcome():
    print('welcome')
    return render_template('welcome.html')  # 显示进入界面

# 主界面路由
@app.route('/home')
def home():
    return render_template('index1.html')  # 跳转到主界面
  
@app.route('/ozone_map')
def ozone_map():
    return render_template('ozone_map.html')  # 跳转到主界面

# 臭氧浓度相关性分析
@app.route('/page1')
def ozone_forecast():
    return render_template('page1.html')

# 臭氧浓度相关性分析
@app.route('/SHIJIAN_2022')
def SHIJIAN_2022():
    return render_template('SHIJIAN_2022.html')

# 温度地图
@app.route('/tempreture_map')
def tempreture_map():
    return render_template('tempreture_map.html')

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
  

# 系统使用的监测规范说明
@app.route('/Warning')
def Warn():
    return render_template('Warn.html')

# 风场
@app.route('/FC')
def feng_chang():
    return send_from_directory('static/wind-js-leaflet/demo', 'FengChang.html')

@app.route('/get_ozone_data', methods=['POST'])
def get_ozone_data():
    data = request.get_json()  # 从前端获取 JSON 数据
    selected_date = data.get('selected_date')  # 从前传递的日期格式为 'Y-m-d'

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

    # 将数据转化为 JSON 格式，  于前端使用
    data = df.to_dict(orient='index')
    # 格式化后返回
    return jsonify(data)

class Ws_Param(object):
    def __init__(self, APPID, APIKey, APISecret, gpt_url):
        self.APPID = APPID
        self.APIKey = APIKey
        self.APISecret = APISecret
        self.host = urlparse(gpt_url).netloc
        self.path = urlparse(gpt_url).path
        self.gpt_url = gpt_url

    def create_url(self):
        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))
        
        signature_origin = "host: " + self.host + "\n"
        signature_origin += "date: " + date + "\n"
        signature_origin += "GET " + self.path + " HTTP/1.1"
        
        signature_sha = hmac.new(self.APISecret.encode('utf-8'), signature_origin.encode('utf-8'),
                               digestmod=hashlib.sha256).digest()
        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')
        
        authorization_origin = f'api_key="{self.APIKey}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
        
        v = {
            "authorization": authorization,
            "date": date,
            "host": self.host
        }
        return self.gpt_url + '?' + urlencode(v)

def gen_params(appid, query):
    data = {
        "header": {
            "app_id": appid,
            "uid": "1234"
        },
        "parameter": {
            "chat": {
                "domain": "generalv3.5",
                "temperature": 0.5,
                "max_tokens": 4096,
                "auditing": "default"
            }
        },
        "payload": {
            "message": {
                "text": [{"role": "user", "content": query}]
            }
        }
    }
    return data

def get_spark_response(appid, api_key, api_secret, question):
    gpt_url = "wss://spark-api.xf-yun.com/v3.5/chat"
    response_text = []
    
    def on_message(ws, message):
        data = json.loads(message)
        code = data['header']['code']
        if code != 0:
            print(f'请求错误: {code}, {data}')
            ws.close()
        else:
            choices = data["payload"]["choices"]
            status = choices["status"]
            content = choices["text"][0]["content"]
            response_text.append(content)
            if status == 2:
                ws.close()

    def on_error(ws, error):
        print("### error:", error)

    def on_close(ws):
        print("### closed ###")

    def on_open(ws):
        data = json.dumps(gen_params(appid=ws.appid, query=ws.query))
        ws.send(data)

    wsParam = Ws_Param(appid, api_key, api_secret, gpt_url)
    websocket.enableTrace(False)
    wsUrl = wsParam.create_url()
    
    ws = websocket.WebSocketApp(
        wsUrl,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close,
        on_open=on_open
    )
    ws.appid = appid
    ws.query = question
    ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE})
    
    return ''.join(response_text)

@app.route('/ask', methods=['POST'])
def ask():
    try:
        data = request.get_json()
        question = data.get('question')
        
        # 配置讯飞星火API参数
        appid = "44bd03ac"
        api_key = "cfb59d44e72e4464073b20aab1b58a82"
        api_secret = "ODM2ZDc2MzJmM2Q0YWY4MDI4MzFkOTBh"
        
        # 调用星火API获取回答
        response = get_spark_response(appid, api_key, api_secret, question)
        
        return jsonify({
            'status': 'success',
            'answer': response
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
