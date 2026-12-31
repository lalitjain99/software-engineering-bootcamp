from app.services import products


def test_get_products_returns_products(client, sample_products, monkeypatch):

    def fake_get_all_products(session):
        return sample_products

    monkeypatch.setattr(products, "get_all_products", fake_get_all_products)

    response = client.get("api/v1/products/")

    assert response.status_code == 200
