from app.services import products


def test_get_products_returns_products(client, sample_products, monkeypatch):

    def fake_get_all_products(session):
        return sample_products

    monkeypatch.setattr(
        products.product_repository, "get_all_products", fake_get_all_products
    )

    response = client.get("/api/v1/products/")

    assert response.status_code == 200
    data = response.json()

    assert data == [
        {
            "id": 1,
            "name": "Laptop",
            "sku": "LAP-001",
            "price_minor": 4500000,
        },
        {
            "id": 2,
            "name": "Keyboard",
            "sku": "KEY-001",
            "price_minor": 150000,
        },
    ]


def test_get_products_returns_empty_list(client, monkeypatch):
    def fake_get_all_products(session):
        return []

    monkeypatch.setattr(
        products.product_repository, "get_all_products", fake_get_all_products
    )

    response = client.get("/api/v1/products/")

    assert response.status_code == 200
    data = response.json()

    assert data == []


def test_get_product_by_id_returns_product(client, sample_products, monkeypatch):
    def fake_get_product_by_id(session, product_id):
        return next(
            (product for product in sample_products if product.id == product_id),
            None,
        )

    monkeypatch.setattr(
        products.product_repository, "get_product_by_id", fake_get_product_by_id
    )

    response = client.get("/api/v1/products/1")

    assert response.status_code == 200

    data = response.json()

    assert data == {"id": 1, "name": "Laptop", "sku": "LAP-001", "price_minor": 4500000}


def test_get_product_by_id_returns_404_when_product_not_found(client, monkeypatch):

    def fake_get_product_by_id(session, product_id):
        return None

    monkeypatch.setattr(
        products.product_repository, "get_product_by_id", fake_get_product_by_id
    )
    response = client.get("/api/v1/products/999")

    assert response.status_code == 404

    data = response.json()

    assert data == {"detail": "Product with ID 999 not found"}
