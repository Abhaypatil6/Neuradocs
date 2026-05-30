def test_stats_endpoint(client):
    response = client.get("/stats")

    assert response.status_code == 200
    assert response.json()["documents"] == 1
    assert response.json()["vectors"] == 3
