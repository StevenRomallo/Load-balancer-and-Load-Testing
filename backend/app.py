import math, os, socket, time
from flask import Flask, jsonify
app = Flask(__name__)
@app.get('/')
def index():
    return jsonify(lab_id=os.environ.get('LAB_ID', 'PENDING_LAB_ID'), served_by_container_id=socket.gethostname())
@app.get('/health')
def health():
    return jsonify(status='healthy')
@app.get('/work')
def work():
    n = int(os.environ.get('WORK_ITERATIONS', '162800'))
    start = time.perf_counter()
    result = sum(math.sqrt(i) for i in range(n))
    return jsonify(lab_id=os.environ.get('LAB_ID', 'PENDING_LAB_ID'), served_by_container_id=socket.gethostname(), iterations=n, result=result, elapsed_ms=(time.perf_counter()-start)*1000)
