#!/usr/bin/env python

# WS server that sends messages at random intervals

import asyncio
import datetime
import random
import websockets

async def time(websocket, path):
    while True:
        now = datetime.datetime.utcnow().isoformat() + "Z"
        now = now + ':' + '{"name":"FT-GW00","id":"*","command":"report","from":"/FT-GW00/Modbus/Event","data_num":"58","time":"2021-07-23 17:57:36","data":[{"path":"PFC_CURRENT_IN1","datatype":"FLOAT32","value":"4","quality":"192"},{"path":"PFC_CURRENT_IN2","datatype":"FLOAT32","value":"4.661","quality":"192"}]}'
        await websocket.send(now)
        #await asyncio.sleep(random.random() * 3)
        await asyncio.sleep(1)

start_server = websockets.serve(time, "127.0.0.1", 1234)

asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()