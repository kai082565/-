import threading
import time

from flask import Flask, render_template

from gpiozero import OutputDevice

# 接線：繼電器 IN 腳接這個 GPIO（依實際接線修改）
RELAY_PIN = 17
# 部分繼電器模組是低電位觸發（active_high=False），請依模組規格調整
relay = OutputDevice(RELAY_PIN, active_high=True, initial_value=False)

PULSE_SECONDS = 0.5   # 模擬按一下的時間
COOLDOWN_SECONDS = 3  # 防止連點造成誤動作

app = Flask(__name__)

_lock = threading.Lock()
_last_trigger_time = 0.0


def _pulse():
    relay.on()
    time.sleep(PULSE_SECONDS)
    relay.off()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/trigger", methods=["POST"])
def trigger():
    global _last_trigger_time

    with _lock:
        now = time.time()
        if now - _last_trigger_time < COOLDOWN_SECONDS:
            return {"ok": False, "message": "操作太頻繁，請稍後再試"}, 429
        _last_trigger_time = now

    threading.Thread(target=_pulse, daemon=True).start()
    return {"ok": True, "message": "已送出觸發訊號"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
