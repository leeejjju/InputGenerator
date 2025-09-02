import logging
import json
import random
import time
from flask import Flask, request, jsonify

# ------------------------------------------------------------------
# 1. JSON 형식으로 로그를 출력하는 커스텀 포맷터
# ------------------------------------------------------------------
class JsonFormatter(logging.Formatter):
    def format(self, record):
        # 기본 로그 정보
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        
        # extra로 넘겨진 커스텀 필드를 log_record에 추가
        # 기본 속성이 아닌 것들만 추가하여 중복 방지
        default_keys = logging.LogRecord('', '', '', '', '', '', '', '').__dict__.keys()
        for key, value in record.__dict__.items():
            if key not in default_keys:
                log_record[key] = value
                
        return json.dumps(log_record)

# 실제로 로그를 찍기 위한 로거 초기화 (logging 라이브러리 사용) 
def setup_logger():
    logger = logging.getLogger("input_generator")
    logger.setLevel(logging.INFO)
    
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
   
    # 이미 핸들러가 있으면 삭제하고 다시 초기화 
    if logger.hasHandlers():
        logger.handlers.clear()
    logger.addHandler(handler)
    return logger

logger = setup_logger()

# ------------------------------------------------------------------
# 2. Flask 웹 서버 엔드포인트 (logger 호출 부분 수정됨)
# ------------------------------------------------------------------

app = Flask(__name__)

"""헬스 체크용 엔드포인트, 항상 정상 로그 발생"""
@app.route('/')
def health_check():
    # [FIX] extra_info -> extra
    extra_data = {
        "source_ip": request.remote_addr,
        "endpoint": request.path,
        "method": request.method,
        "status_code": 200
    }
    logger.info("Health check endpoint was called.", extra=extra_data)
    return jsonify({"status": "ok"}), 200

"""접근 시마다 랜덤하게 다른 종류의 로그를 생성하는 메인 엔드포인트"""
@app.route('/data')
def generate_log():
    
    event_type = random.choices(["NORMAL", "WARNING", "ERROR"], weights=[85, 10, 5], k=1)[0]
    
    user_id = f"user_{random.randint(1, 100)}"
    request_id = f"req_{int(time.time())}{random.randint(100,999)}"

    # [FIX] extra_info -> extra
    base_extra_data = {
        "source_ip": request.remote_addr,
        "endpoint": request.path,
        "method": request.method,
        "user_id": user_id, 
        "request_id": request_id
    }

    if event_type == "NORMAL":
        extra_data = {**base_extra_data, "status_code": 200}
        logger.info(f"Data processed successfully for {user_id}", extra=extra_data)
        return jsonify({"message": "Data processed successfully"}), 200
        
    elif event_type == "WARNING":
        extra_data = {**base_extra_data, "status_code": 404}
        logger.warning(f"Resource not found for user {user_id}", extra=extra_data)
        return jsonify({"warning": "Resource not found"}), 404
        
    else: # ERROR
        extra_data = {**base_extra_data, "status_code": 500, "error_code": "DB_CONN_FAIL"}
        logger.error(f"Database connection failed while processing request for {user_id}", extra=extra_data)
        return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Flask의 기본로거(werkzeung) 비활성화 (json형식으로 대체했으니께)
    log = logging.getLogger('werkzeug')
    log.disabled = True
    app.run(host='0.0.0.0', port=5000)
