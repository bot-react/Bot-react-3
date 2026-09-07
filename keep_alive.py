from threading import Thread
from flask import Flask

app = Flask('')


@app.route('/')
def home():
    return 'Bot is alive!'


def run():
    # Render sẽ tự động cấp cổng 8080 hoặc đọc từ môi trường
    app.run(host='0.0.0.0', port=8080)


def keep_alive():
    t = Thread(target=run)
    t.start()