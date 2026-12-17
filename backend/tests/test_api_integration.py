"""Pengujian Integrasi API: Auth, Upload/Confirm Struk, CRUD Transaksi, Isolasi User & Dashboard."""

from fastapi.testclient import TestClient


def _register_and_headers(client: TestClient, name: str, email: str) -> dict[str, str]:
    res = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "password123"},
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_full_receipt_upload_confirm_and_crud_flow(client: TestClient) -> None:
    headers_a = _register_and_headers(client, "User A", "a@example.com")
    headers_b = _register_and_headers(client, "User B", "b@example.com")

    # 1. Daftar kategori bawaan
    cats = client.get("/api/categories", headers=headers_a)
    assert cats.status_code == 200
    cat_id = cats.json()[0]["id"]

    # 2. Upload struk valid -> HTTP 201
    upload_res = client.post(
        "/api/receipts/upload",
        headers=headers_a,
        files={"file": ("struk.png", b"dummy-png-content", "image/png")},
    )
    assert upload_res.status_code == 201
    upload_data = upload_res.json()
    receipt_id = upload_data["receipt_id"]
    assert upload_data["processing_status"] == "waiting_for_review"
    assert upload_data["evaluation"]["grade"] in {"A", "B", "C", "D"}

    # 3. Upload file ilegal -> HTTP 400
    bad_upload = client.post(
        "/api/receipts/upload",
        headers=headers_a,
        files={"file": ("malware.exe", b"mz", "application/octet-stream")},
    )
    assert bad_upload.status_code == 400

    # 4. Konfirmasi hasil review menjadi transaksi -> HTTP 201
    confirm_res = client.post(
        f"/api/receipts/{receipt_id}/confirm",
        headers=headers_a,
        json={
            "category_id": cat_id,
            "store_name": "Minimarket Nusantara",
            "transaction_date": "2026-12-14",
            "notes": "Sudah dikoreksi",
            "items": [
                {"item_name": "Air Mineral", "quantity": 2, "unit_price": 5000},
                {"item_name": "Roti Tawar", "quantity": 1, "unit_price": 15000},
            ],
        },
    )
    assert confirm_res.status_code == 201
    tx_data = confirm_res.json()
    tx_id = tx_data["id"]
    assert tx_data["total_amount"] == "25000.00"

    # 5. Isolasi kepemilikan: User B tidak boleh membaca/mengubah transaksi User A
    forbidden_get = client.get(f"/api/transactions/{tx_id}", headers=headers_b)
    assert forbidden_get.status_code == 403

    # 6. Validasi Pydantic: harga negatif ditolak (HTTP 422)
    invalid_tx = client.post(
        "/api/transactions",
        headers=headers_a,
        json={
            "category_id": cat_id,
            "transaction_date": "2026-12-14",
            "store_name": "Toko X",
            "items": [{"item_name": "Barang", "quantity": 1, "unit_price": -100}],
        },
    )
    assert invalid_tx.status_code == 422

    # 7. Dashboard summary & Audit logs
    summary_res = client.get("/api/dashboard/summary?month=12&year=2026", headers=headers_a)
    assert summary_res.status_code == 200
    assert summary_res.json()["total_expense"] == "25000.00"
    assert summary_res.json()["transaction_count"] == 1

    audit_res = client.get("/api/audit-logs", headers=headers_a)
    assert audit_res.status_code == 200
    assert audit_res.json()["memory_summary"]["total_requests"] > 0

    # 8. Update & Delete transaksi
    upd_res = client.put(
        f"/api/transactions/{tx_id}",
        headers=headers_a,
        json={"store_name": "Minimarket Nusantara Updated"},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["store_name"] == "Minimarket Nusantara Updated"

    del_res = client.delete(f"/api/transactions/{tx_id}", headers=headers_a)
    assert del_res.status_code == 200
