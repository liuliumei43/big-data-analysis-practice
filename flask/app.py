from flask import Flask, render_template

app = Flask(__name__)

# 首页路由
@app.route('/')
def home():
    return render_template('index1.html')

# 臭氧浓度预测结果页面路由
@app.route('/page1')
def ozone_forecast():
    return render_template('page1.html')

if __name__ == '__main__':
    app.run(debug=True)  # Set debug=True for better development experience
