# pip install websocket-client
import os
import websocket
import time

from util import file_util

WS_SERVER_URL = os.environ.get('WS_SERVER_URL', 'ws://localhost:8080/websocket/workload-backend/0')
RECONNECT_INTERVAL = 5

SSH_HOST = os.environ.get('SSH_HOST', '')
SSH_PASSWORD = os.environ.get('SSH_PASSWORD', '')

def on_message(ws, message):
    msgs=message.split(":")
    msg_type=msgs[0]
    md5=msgs[1]
    file_path=msgs[2]
    voice_id=msgs[3]
    parameters=msgs[4]

    file_name = os.path.basename(file_path)
    if msg_type=='tts':
        file_util.execute_command(f"scp root@{SSH_HOST}:{file_path} /tmp/{file_name}")
        file_util.execute_command(f"/home/wennaisong/miniconda3/envs/bertvits/bin/python /data/workdir/inference_router.py /tmp/{file_name} /data/workdir/bert_pretrained_models/{voice_id} {parameters}")
        output_file_name=file_name.replace(".txt","_output.wav")

        file_util.execute_command(f"scp /tmp/{output_file_name} root@{SSH_HOST}:/tmp")
    elif msg_type=='vc':
        pass
    else:
        raise Exception(f'Unsupported message type: {msg_type}')

    print(message)

def on_error(ws, error):
    print(error)

def on_close(ws, close_status_code, close_msg):
    print(f"WebSocket closed with status code: {close_status_code} , message: {close_msg}")

def on_open(ws):
    ws.send("Hello, Server!")

def run_websocket():
    ws = websocket.WebSocketApp(WS_SERVER_URL,
                                on_message=on_message,
                                on_error=on_error,
                                on_close=on_close)
    ws.on_open = on_open
    ws.run_forever()

while True:
    try:
        run_websocket()
    except Exception as e:
        print("Failed to connect to WebSocket server: " + str(e))
        time.sleep(RECONNECT_INTERVAL)