from datetime import datetime
import hashlib
import base64
import json
import os
from models import Log

def get_time():
    return datetime.now().strftime("%d-%m-%Y, %H:%M:%S:%f")

def base64_encode(data):
    return base64.b64encode(data.encode("utf-8")).decode("utf-8")

def base64_decode(data):
    return base64.b64decode(data.encode("utf-8")).decode("utf-8")

def get_hash256(data):
    return hashlib.sha256(data.encode("UTF-8")).hexdigest()

def get_ip(self):
    return self.request.headers.get('X-Forwarded-For', '')

def get_ip2(self):
    return self.request.remote_ip

def write_log(data):
    Log.create(data=data)
