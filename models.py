from peewee import *
from datetime import datetime

db = SqliteDatabase('weather_data1.db')

class BaseModel(Model):
    class Meta:
        database = db

class WeatherData(BaseModel):
    id = PrimaryKeyField(unique = True)
    degrees = TextField(null = False)
    pressure = TextField(null = True)
    wdata = TextField(null = False)
    coords = TextField(null = True)
    status = IntegerField(null = False)
    datetime = DateTimeField(default=datetime.now)
    
    class Meta:
        db_table = 'weather_data'

class Log(BaseModel):
    id = PrimaryKeyField(unique = True)
    data = TextField(null = False)
    datetime = DateTimeField(default=datetime.now)
    
    class Meta:
        db_table = 'log'
