# 한판 즐겨봐

보드게임 쇼핑몰. 고객 사이트와 관리자 페이지, MySQL(Windows Docker).
Stamp Desk 승인형 처리 에이전트가 어댑터 API로 붙는 실제 관리 대상이다.

## 실행

Windows에서 DB:
```powershell
docker compose up -d
```

백엔드:
```bash
cd backend
pip install -r requirements.txt
DB_HOST=127.0.0.1 DB_PORT=3307 uvicorn app.main:app --port 8020
# 쇼핑몰 http://localhost:8020  관리자 http://localhost:8020/admin
```
