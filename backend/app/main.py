"""한판 즐겨봐 — 보드게임 쇼핑몰 + 관리자 + 어댑터 API."""
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from . import db

app = FastAPI(title="한판 즐겨봐")
_cands = [Path(__file__).resolve().parents[2] / "frontend", Path("/frontend")]
FRONT = next((c for c in _cands if c.exists()), _cands[0])

@app.get("/")
def shop_page(): return FileResponse(FRONT / "shop.html")

@app.get("/admin")
def admin_page(): return FileResponse(FRONT / "admin.html")

@app.get("/api/products")
def products():
    return db.all_rows("SELECT * FROM product WHERE visible=1 ORDER BY price")

@app.get("/api/products/{pid}")
def product(pid: str):
    row = db.one("SELECT * FROM product WHERE id=%s", (pid,))
    if not row: raise HTTPException(404, "상품 없음")
    return row

@app.post("/api/orders")
def create_order(payload: dict):
    items = payload.get("items", [])
    total = 0
    for item in items:
        p = db.one("SELECT * FROM product WHERE id=%s", (item["product_id"],))
        if not p or p["stock"] < item.get("qty", 1):
            raise HTTPException(400, "재고 부족")
        total += p["price"] * item.get("qty", 1)
    oid = db.uid()
    db.execute("INSERT INTO shop_order(id,customer_ref,total,status,tracking_no) VALUES (%s,%s,%s,'paid',%s)",
               (oid, payload.get("customer_ref", "visitor"), total, f"TRK{oid[:4].upper()}"))
    for item in items:
        p = db.one("SELECT * FROM product WHERE id=%s", (item["product_id"],))
        db.execute("INSERT INTO order_item VALUES (%s,%s,%s,%s,%s)",
                   (db.uid(), oid, item["product_id"], item.get("qty", 1), p["price"]))
        db.execute("UPDATE product SET stock=stock-%s WHERE id=%s", (item.get("qty", 1), item["product_id"]))
    return {"id": oid, "total": total, "status": "paid"}

# 관리자
@app.get("/api/admin/products")
def admin_products():
    return db.all_rows("SELECT * FROM product ORDER BY stock")

class ProductIn(BaseModel):
    name: str; price: int; stock: int = 0
    players_min: int = 1; players_max: int = 4
    play_time: int = 60; weight: float = 2.0; category: str = "가족"
    description: str = ""; image_url: str = ""

@app.post("/api/admin/products")
def create_product(body: ProductIn):
    pid = db.uid()
    try: db.execute("ALTER TABLE product ADD COLUMN image_url TEXT")
    except Exception: pass
    db.execute("INSERT INTO product(id,name,price,stock,players_min,players_max,play_time,weight,category,visible,description,image_url) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,1,%s,%s)",
               (pid, body.name, body.price, body.stock, body.players_min, body.players_max,
                body.play_time, body.weight, body.category, body.description, body.image_url))
    return db.one("SELECT * FROM product WHERE id=%s", (pid,))

@app.post("/api/admin/products/{pid}/stock")
def adjust_stock(pid: str, payload: dict):
    db.execute("UPDATE product SET stock=GREATEST(stock+%s,0) WHERE id=%s", (int(payload.get("delta", 0)), pid))
    return db.one("SELECT * FROM product WHERE id=%s", (pid,))

@app.post("/api/admin/products/{pid}/visibility")
def visibility(pid: str, payload: dict):
    db.execute("UPDATE product SET visible=%s WHERE id=%s", (1 if payload.get("visible") else 0, pid))
    return db.one("SELECT * FROM product WHERE id=%s", (pid,))

@app.delete("/api/admin/products/{pid}")
def delete_product(pid: str):
    db.execute("DELETE FROM product WHERE id=%s", (pid,))
    return {"ok": True}


def orders_with_items(rows):
    for r in rows:
        r["items"] = db.all_rows(
            "SELECT oi.product_id, p.name AS product_name, oi.qty, oi.price "
            "FROM order_item oi JOIN product p ON p.id=oi.product_id WHERE oi.order_id=%s", (r["id"],))
    return rows

@app.get("/api/admin/orders")
def admin_orders():
    return orders_with_items(db.all_rows("SELECT * FROM shop_order ORDER BY ordered_at DESC"))

@app.post("/api/admin/orders/{oid}/status")
def order_status(oid: str, payload: dict):
    db.execute("UPDATE shop_order SET status=%s WHERE id=%s", (payload["status"], oid))
    return db.one("SELECT * FROM shop_order WHERE id=%s", (oid,))

# 어댑터 API — Stamp Desk 허용 도구가 호출하는 경계
@app.get("/adapter/products")
def adapter_products(): return products()

@app.get("/adapter/stock/{pid}")
def adapter_stock(pid: str): return product(pid)

@app.post("/adapter/stock/{pid}/adjust")
def adapter_adjust(pid: str, payload: dict): return adjust_stock(pid, payload)

@app.post("/adapter/products")
def adapter_create(body: ProductIn): return create_product(body)

@app.post("/adapter/products/{pid}/hide")
def adapter_hide(pid: str): return visibility(pid, {"visible": False})

@app.get("/adapter/orders/{oid}")
def adapter_order(oid: str):
    row = db.one("SELECT * FROM shop_order WHERE id=%s", (oid,))
    if not row: raise HTTPException(404, "주문 없음")
    return orders_with_items([row])[0]


@app.get("/api/inquiries")
def inquiries():
    return db.all_rows("SELECT * FROM inquiry ORDER BY created_at DESC")

@app.post("/api/inquiries")
def create_inquiry(payload: dict):
    iid = db.uid()
    db.execute("INSERT INTO inquiry(id,customer_ref,title,body) VALUES (%s,%s,%s,%s)",
               (iid, payload.get("customer_ref", "visitor"), payload["title"], payload.get("body", "")))
    return db.one("SELECT * FROM inquiry WHERE id=%s", (iid,))

@app.get("/api/member")
def member():
    return db.one("SELECT * FROM member WHERE id='m-demo'")

@app.get("/api/orders")
def my_orders():
    return orders_with_items(db.all_rows("SELECT * FROM shop_order ORDER BY ordered_at DESC LIMIT 20"))


@app.get("/api/admin/inquiries")
def admin_inquiries():
    return db.all_rows("SELECT * FROM inquiry ORDER BY created_at DESC")

@app.post("/api/admin/inquiries/{iid}/status")
def inquiry_status(iid: str, payload: dict):
    db.execute("UPDATE inquiry SET status=%s WHERE id=%s", (payload["status"], iid))
    return db.one("SELECT * FROM inquiry WHERE id=%s", (iid,))

@app.get("/api/admin/members")
def admin_members():
    return db.all_rows("SELECT * FROM member ORDER BY created_at")

# 어댑터 확장 — 상품 수정, 문의, 인증, 멱등
import os, json as _json
from fastapi import Header

def _adapter_auth(x_api_key: str = Header(default="")):
    key = os.environ.get("ADAPTER_API_KEY", "")
    if key and x_api_key != key:
        raise HTTPException(401, "adapter api key required")

def _idem(key):
    if not key: return None
    row = db.one("SELECT result FROM idempotency_key WHERE k=%s", (key,))
    return _json.loads(row["result"]) if row else None

def _idem_save(key, result):
    if key:
        db.execute("INSERT IGNORE INTO idempotency_key(k,result) VALUES (%s,%s)",
                   (key, _json.dumps(result, ensure_ascii=False, default=str)))

@app.patch("/adapter/products/{pid}")
def adapter_update(pid: str, payload: dict, x_api_key: str = Header(default=""),
                   idempotency_key: str = Header(default="")):
    _adapter_auth(x_api_key)
    cached = _idem(idempotency_key)
    if cached: return cached
    fields = {k: payload[k] for k in
              ("name","price","stock","category","description","image_url","players_min","players_max","play_time","weight")
              if k in payload}
    if not fields: raise HTTPException(400, "no fields")
    sets = ", ".join(f"{k}=%s" for k in fields)
    db.execute(f"UPDATE product SET {sets} WHERE id=%s", (*fields.values(), pid))
    result = db.one("SELECT * FROM product WHERE id=%s", (pid,))
    _idem_save(idempotency_key, result)
    return result

@app.get("/adapter/inquiries")
def adapter_inquiries(x_api_key: str = Header(default="")):
    _adapter_auth(x_api_key)
    return db.all_rows("SELECT * FROM inquiry ORDER BY created_at DESC")

@app.post("/adapter/inquiries/{iid}/answer")
def adapter_answer(iid: str, payload: dict, x_api_key: str = Header(default="")):
    _adapter_auth(x_api_key)
    try:
        db.execute("ALTER TABLE inquiry ADD COLUMN answer TEXT")
    except Exception:
        pass
    db.execute("UPDATE inquiry SET answer=%s, status='answered' WHERE id=%s",
               (payload.get("answer", ""), iid))
    return db.one("SELECT * FROM inquiry WHERE id=%s", (iid,))


@app.post("/adapter/images")
def adapter_image(payload: dict, x_api_key: str = Header(default="")):
    """이미지 업로드 (base64). 반환 URL을 상품 image_url에 넣는다."""
    _adapter_auth(x_api_key)
    import base64
    data = payload.get("data", "")
    if "," in data: data = data.split(",", 1)[1]
    raw = base64.b64decode(data)
    if len(raw) > 5_000_000: raise HTTPException(413, "image too large")
    ext = payload.get("ext", "jpg").lower().strip(".")
    if ext not in ("jpg", "jpeg", "png", "webp"): raise HTTPException(400, "bad ext")
    name = db.uid() + "." + ext
    img_dir = Path(__file__).resolve().parents[2] / "images"
    img_dir.mkdir(exist_ok=True)
    (img_dir / name).write_bytes(raw)
    return {"url": f"https://shop.hyeheaglab.com/images/{name}"}

@app.get("/images/{name}")
def serve_image(name: str):
    path = Path(__file__).resolve().parents[2] / "images" / Path(name).name
    if not path.exists(): raise HTTPException(404, "no image")
    return FileResponse(path)
