def test_ingest_endpoint(client):
    response = client.post(
        "/ingest",
        json={"urls": ["https://example.com/docs"], "namespace": "docs"},
    )

    assert response.status_code == 202
    payload = response.json()
    assert payload["indexed_documents"] == 1
    assert payload["namespace"] == "docs"
