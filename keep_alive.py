# keep_alive.py
import os
from threading import Thread
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    # простой endpoint для проверки — возвращает 200 OK
    return "OK", 200

def _run_web():
    # Replit выставляет переменную окружения PORT — используем её
    port = int(os.environ.get("PORT", 8080))
    # host 0.0.0.0 чтобы слушать все интерфейсы
    app.run(host="0.0.0.0", port=port)

def keep_alive():
    """
    Запускает Flask в отдельном демоническом потоке.
    Вызывается из основного файла перед запуском бота.
    """
    t = Thread(target=_run_web)
    t.daemon = True
    t.start()