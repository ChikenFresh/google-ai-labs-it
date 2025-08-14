from models import (
    db,
    WeatherData,
    Log
)
from wtools import (
    get_time,
    base64_encode,
    base64_decode,
    get_hash256,
    get_ip,
    write_log
)
import tornado.httpserver
import tornado.ioloop
import tornado.websocket
import tornado.web
import asyncio
import json
import sys
import ssl

class WebSocketHandler(tornado.websocket.WebSocketHandler):
    def check_origin(self, origin):
        return True

    def open(self):
        client_ip = self.request.remote_ip
        msg_text = f"WebSocket open. IP: {client_ip}"
        write_log(msg_text)
        print(msg_text)

    def on_message(self, data):
        try:
            data = base64_decode(data)
            package = json.loads(data)
            action = package["action"]
            container = package["container"]

            if action == "send":
                container = json.loads(container)

                _degrees = container["target"]
                _pressure = container["sender"]
                _wdata = container["message"]

                _coords = str(get_ip(self)).split(",")[0] if _pressure else "none_ip"
                _datetime = get_time()

                row = {
                    "status":0,
                    "datetime": _datetime,
                    "degrees": _degrees,
                    "pressure": _pressure,
                    "wdata":_wdata,
                    "coords": _coords
                }
                WeatherData.create(**row)
                msg_text = f"Action: send; trgt={_degrees}; sndr={_pressure}"
                write_log(msg_text)
                print(msg_text)
            if action == "recv":
                container = json.loads(container)
                _pressure = container["sender"]

                with db:
                    records = WeatherData.select().where(WeatherData.degrees == _pressure)
                    if not records:
                        self.write_message("NO_MESSAGES")
                        return
                    for row in records:
                        _target = row.degrees
                        _sender = row.pressure
                        _message = row.wdata
                        _coords = row.coords
                        _time = row.datetime

                        obj = {
                            "target":_target,
                            "sender":_sender,
                            "message":_message,
                            "ip":_coords,
                            "time":_time
                        }

                        container = json.dumps(obj)
                        self.write_message(container)
                        row.delete_instance()
                        
                    self.write_message("END_OF_MESSAGES")
                msg_text = f"Action: recv; sndr={_pressure}"
                write_log(msg_text)
                print(msg_text)
        except Exception as e:
            print(f"Fatal error: {e}")

    def on_close(self):
        client_ip = self.request.remote_ip
        msg_text = f"WebSocket close. IP: {client_ip}"
        write_log(msg_text)
        print(msg_text)

def get_ip2(self):
    return self.request.remote_ip

if __name__ == "__main__":
    with db:
        db.create_tables([WeatherData, Log])
    
    app = tornado.web.Application([(r"/ws", WebSocketHandler)])
    server = tornado.httpserver.HTTPServer(app)
    server.listen(443)

    tornado.ioloop.IOLoop.current().start()
