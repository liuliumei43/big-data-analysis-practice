from flask import Flask, render_template

app = Flask(__name__)

# 进入页面路由
@app.route('/')
def welcome():
    return render_template('welcome.html')  # 显示进入界面

# 主界面路由
@app.route('/home')
def home():
    return render_template('index1.html')  # 跳转到主界面

# 臭氧浓度预测结果页面路由
@app.route('/page1')
def ozone_forecast():
    return render_template('page1.html')

if __name__ == '__main__':
    app.run(debug=True)
