import io
from pathlib import Path
from unittest.mock import patch


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat_empty_question_rejected(client):
    response = client.post("/api/chat", json={"question": ""})
    assert response.status_code == 422


def test_get_nonexistent_conversation(client):
    response = client.get("/api/conversations/999999")
    assert response.status_code == 404


def test_upload_unsupported_extension_rejected(client):
    file_content = io.BytesIO(b"executable binary data")
    response = client.post(
        "/api/documents/upload",
        files={"file": ("malware.exe", file_content, "application/octet-stream")},
    )
    assert response.status_code == 400


def test_upload_oversized_file_rejected(client):
    oversized_bytes = b"A" * (10 * 1024 * 1024 + 10)
    response = client.post(
        "/api/documents/upload",
        files={"file": ("huge_manual.txt", io.BytesIO(oversized_bytes), "text/plain")},
    )
    assert response.status_code == 413


def test_upload_empty_txt_file_rejected(client):
    response = client.post(
        "/api/documents/upload",
        files={"file": ("empty.txt", io.BytesIO(b"   \n  "), "text/plain")},
    )
    assert response.status_code == 400


def test_upload_valid_txt_duplicate_and_delete(client):
    content = b"Company Policy: Remote work is permitted up to 3 days per week with manager approval."
    res1 = client.post(
        "/api/documents/upload",
        files={"file": ("remote_policy.txt", io.BytesIO(content), "text/plain")},
    )
    assert res1.status_code == 200
    doc_data = res1.json()["document"]
    assert doc_data["status"] == "indexed"
    doc_id = doc_data["id"]

    # Duplicate content must return HTTP 409
    res2 = client.post(
        "/api/documents/upload",
        files={"file": ("remote_policy_copy.txt", io.BytesIO(content), "text/plain")},
    )
    assert res2.status_code == 409

    # Clean up uploaded test document & vectors
    del_res = client.delete(f"/api/documents/{doc_id}")
    assert del_res.status_code == 200


def test_chat_grounded_response_and_history(client):
    doc_text = b"Annual Leave Policy: Full-time employees are entitled to 22 days of paid annual leave."
    upload_res = client.post(
        "/api/documents/upload",
        files={"file": ("leave_policy.txt", io.BytesIO(doc_text), "text/plain")},
    )
    assert upload_res.status_code == 200
    doc_id = upload_res.json()["document"]["id"]

    try:
        with patch("app.api.chat.generate_answer", return_value="Employees receive 22 days of paid annual leave."):
            chat_res = client.post(
                "/api/chat",
                json={"question": "How many days of annual leave do employees get?"},
            )
            assert chat_res.status_code == 200
            data = chat_res.json()
            assert "22 days" in data["answer"]
            assert len(data["sources"]) >= 1
            assert data["sources"][0]["document_name"] == "leave_policy.txt"

            # Verify conversation persisted
            conv_id = data["conversation_id"]
            conv_res = client.get(f"/api/conversations/{conv_id}")
            assert conv_res.status_code == 200
            assert len(conv_res.json()["messages"]) == 2
    finally:
        client.delete(f"/api/documents/{doc_id}")


def test_chat_llm_api_failure_handled_gracefully(client):
    doc_text = b"Expense Policy: Submit travel receipts within 14 days of trip completion."
    upload_res = client.post(
        "/api/documents/upload",
        files={"file": ("expense_policy.txt", io.BytesIO(doc_text), "text/plain")},
    )
    assert upload_res.status_code == 200
    doc_id = upload_res.json()["document"]["id"]

    try:
        with patch("app.api.chat.generate_answer", side_effect=RuntimeError("Groq API timeout")):
            chat_res = client.post(
                "/api/chat",
                json={"question": "What is the deadline for travel receipts?"},
            )
            assert chat_res.status_code == 500
            assert "Groq API timeout" not in chat_res.text
    finally:
        client.delete(f"/api/documents/{doc_id}")
