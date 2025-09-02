import requests
import time
import random

URL_DATA = "http://localhost:5000/data"
URL_HEALTH = "http://localhost:5000/"

print("Starting periodic requests... Press [CTRL+C] to stop.")

while True:
    try:
        # 80% 확률로 /data, 20% 확률로 /를 호출하여 실제 트래픽과 유사하게 만듭니다.
        url_to_hit = random.choices([URL_DATA, URL_HEALTH], weights=[80, 20], k=1)[0]
        
        requests.get(url_to_hit, timeout=5) # 5초 타임아웃 설정
        print(f"Request sent to {url_to_hit}")

        # 0.2초에서 1.5초 사이의 랜덤한 시간 동안 대기합니다.
        sleep_time = random.uniform(0.2, 1.5)
        time.sleep(sleep_time)

    except requests.exceptions.ConnectionError:
        print(f"Connection to server failed. Retrying in 5 seconds...")
        time.sleep(5)
    except KeyboardInterrupt:
        print("\nStopping the script.")
        break
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        time.sleep(1)
