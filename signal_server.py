import os
from flask import Flask, request, jsonify

app = Flask(__name__)
device_database = {}

@app.route('/update_ip', methods=['POST'])
def update_ip():
    data = request.json if request.is_json else {}
    device_id = data.get('device_id')
    if not device_id:
        return jsonify({"error": "Missing device_id"}), 400
    
    # Render.com передает реальный IP через этот заголовок
    remote_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    # Если адресов несколько (через прокси), берем первый
    if ',' in remote_ip:
        remote_ip = remote_ip.split(',')[0].strip()
        
    device_database[device_id] = remote_ip
    print(f"[SERVER] Device '{device_id}' registered with IP: {remote_ip}")
    return jsonify({"status": "success", "registered_ip": remote_ip})

@app.route('/get_ip', methods=['GET'])
def get_ip():
    device_id = request.args.get('device_id')
    if not device_id:
        return jsonify({"error": "Missing device_id"}), 400
    ip = device_database.get(device_id)
    if ip:
        return jsonify({"device_id": device_id, "ip": ip})
    return jsonify({"error": f"Device '{device_id}' not found"}), 404

if __name__ == '__main__':
    # Render требует, чтобы порт брался из переменной среды PORT
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
