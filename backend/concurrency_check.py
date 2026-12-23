from concurrent.futures import ThreadPoolExecutor

import httpx

BASE_URL = "http://127.0.0.1:8000"
PRODUCT_ID = 1
WAREHOUSE_ID = 1


def get_quantity(client):
    response = client.get("/stock", params={"warehouse_id": WAREHOUSE_ID})
    response.raise_for_status()
    for row in response.json():
        if row["product_id"] == PRODUCT_ID:
            return row["quantity"]
    raise SystemExit("Stock row not found, run seed.py first")


def main():
    body = {
        "product_id": PRODUCT_ID,
        "warehouse_id": WAREHOUSE_ID,
        "movement_type": "OUT",
        "quantity": 1,
    }

    with httpx.Client(base_url=BASE_URL, timeout=60) as client:
        start = get_quantity(client)
        total = start + 5
        print(f"Starting quantity: {start}, sending {total} concurrent OUT requests")

        with ThreadPoolExecutor(max_workers=total) as pool:
            futures = [pool.submit(client.post, "/movements", json=body) for _ in range(total)]
            codes = [future.result().status_code for future in futures]

        final = get_quantity(client)

    print(f"201 Created: {codes.count(201)}")
    print(f"409 Conflict: {codes.count(409)}")
    print(f"Final quantity: {final}")
    print("PASS" if codes.count(201) == start and final == 0 else "FAIL")


if __name__ == "__main__":
    main()
