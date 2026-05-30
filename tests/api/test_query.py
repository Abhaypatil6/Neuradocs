def test_query_endpoint(client):
    response = client.post(
        "/query",
        json={"question": "What is FastAPI?", "top_k": 5, "namespace": "docs"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert "Answer for" in payload["answer"]
    assert payload["namespace"] == "docs"
    assert len(payload["sources"]) == 1
