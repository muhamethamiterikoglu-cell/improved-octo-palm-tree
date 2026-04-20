from flask import Flask, render_template, request
import yfinance as yf
import cv2
import numpy as np
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
if not os.path.exists(UPLOAD_FOLDER): os.makedirs(UPLOAD_FOLDER)

# MOD 1: Matematiksel Tahmin (İsim ile)
def teknik_analiz(hisse):
    try:
        data = yf.download(hisse + ".IS", period='1mo', interval='1d', progress=False)
        rsi = 100 - (100 / (1 + (data['Close'].diff().where(data['Close'].diff() > 0, 0).rolling(14).mean() / 
                                  -data['Close'].diff().where(data['Close'].diff() < 0, 0).rolling(14).mean()))).iloc[-1]
        if rsi < 30: return "GÜÇLÜ AL: Hisse aşırı satım bölgesinde (Ucuz)."
        if rsi > 70: return "GÜÇLÜ SAT: Hisse aşırı alım bölgesinde (Pahalı)."
        return "NÖTR: Trend dengeli, beklemek mantıklı."
    except: return "Hisse bulunamadı."

# MOD 2: Görüntü İşleme (Grafik ile) - PROFESYONEL
def grafik_oku(img_path):
    img = cv2.imread(img_path)
    # Grafikteki mumların yönünü anlamak için basit bir piksel analizi (Green vs Red)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    green_mask = cv2.inRange(hsv, (36, 25, 25), (70, 255,255))
    red_mask = cv2.inRange(hsv, (0, 70, 50), (10, 255, 255))
    if np.sum(green_mask) > np.sum(red_mask): return "GRAFİK ANALİZİ: Alım baskısı yüksek, trend yukarı!"
    return "GRAFİK ANALİZİ: Satış baskısı yüksek, dirençten dönüyor!"

@app.route('/', methods=['GET', 'POST'])
def home():
    res = ""
    if request.method == 'POST':
        if 'hisse_adi' in request.form:
            res = teknik_analiz(request.form['hisse_adi'].upper())
        elif 'file' in request.files:
            file = request.files['file']
            path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(path)
            res = grafik_oku(path)
    return render_template('index.html', sonuc=res)

if __name__ == '__main__': app.run(debug=True)
