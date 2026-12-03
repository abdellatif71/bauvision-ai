from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _login_headers() -> dict[str, str]:
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@bauvision.de", "password": "admin123"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_voice_note_round_trip_creates_transcript_and_extraction() -> None:
    headers = _login_headers()

    project_response = client.post(
        "/api/v1/projects",
        json={
            "name": "Voice Workflow",
            "client_name": "Testkunde",
            "client_contact": "Musterfrau",
            "site_street": "Musterstraße 7",
            "site_zip": "10115",
            "site_city": "Berlin",
            "site_country": "Deutschland",
            "inspection_date": "2026-11-22",
            "notes": "Voice test",
        },
        headers=headers,
    )
    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    inspection_response = client.post(f"/api/v1/projects/{project_id}/inspections", headers=headers)
    assert inspection_response.status_code == 201
    inspection_id = inspection_response.json()["id"]

    image_response = client.post(
        f"/api/v1/inspections/{inspection_id}/images",
        headers=headers,
        files={"file": ("wall.jpg", BytesIO(b"fake-image-data"), "image/jpeg")},
        data={"room_name": "EG / Eingang", "description": "Bild für Sprach-Workflow"},
    )
    assert image_response.status_code == 201
    image_id = image_response.json()["id"]

    voice_response = client.post(
        f"/api/v1/images/{image_id}/voice-note",
        headers=headers,
        files={"file": ("annotation.webm", BytesIO(b"fake-audio-data"), "audio/webm")},
    )
    assert voice_response.status_code == 200
    payload = voice_response.json()
    assert payload["transcript"]
    assert payload["extraction_json"]["schadensart"] in {"Riss", "Feuchtigkeit"}
    assert payload["audio_path"]

    notes_response = client.get(f"/api/v1/images/{image_id}/voice-notes", headers=headers)
    assert notes_response.status_code == 200
    notes = notes_response.json()
    assert len(notes) >= 1
    assert notes[0]["transcript"] == payload["transcript"]


def test_voice_note_confirm_defect_creates_defect() -> None:
    headers = _login_headers()

    project_response = client.post(
        "/api/v1/projects",
        json={
            "name": "Voice Confirm",
            "client_name": "Testkunde",
            "client_contact": "Mustermann",
            "site_street": "Hauptstraße 15",
            "site_zip": "20095",
            "site_city": "Hamburg",
            "site_country": "Deutschland",
            "inspection_date": "2026-11-23",
            "notes": "Confirm test",
        },
        headers=headers,
    )
    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    inspection_response = client.post(f"/api/v1/projects/{project_id}/inspections", headers=headers)
    assert inspection_response.status_code == 201
    inspection_id = inspection_response.json()["id"]

    image_response = client.post(
        f"/api/v1/inspections/{inspection_id}/images",
        headers=headers,
        files={"file": ("voice-wall.jpg", BytesIO(b"fake-image-data"), "image/jpeg")},
        data={"room_name": "Dachgeschoss", "description": "Sprachnotiz Bild"},
    )
    assert image_response.status_code == 201
    image_id = image_response.json()["id"]

    voice_response = client.post(
        f"/api/v1/images/{image_id}/voice-note",
        headers=headers,
        files={"file": ("voice.wav", BytesIO(b"fake-audio-data"), "audio/wav")},
    )
    assert voice_response.status_code == 200
    note_id = voice_response.json()["id"]

    confirm_response = client.post(
        f"/api/v1/voice-notes/{note_id}/confirm-defect",
        headers=headers,
        json={
            "bauteil": "Außenwand",
            "raum_bereich": "Dachgeschoss, neben Fenster",
            "schadensart": "Riss",
            "beschreibung": "Vertikaler Riss, ca. 40 cm lang.",
            "sichtbare_merkmale": ["vertikal", "linienförmig"],
            "geschätzte_abmessungen": "40 cm",
            "dringlichkeit": "mittel",
            "weitere_untersuchungen": True,
        },
    )
    assert confirm_response.status_code == 201
    defect = confirm_response.json()
    assert defect["ai_generated"] is True
    assert defect["inspector_confirmed"] is True
    assert defect["category"] == "Riss"
    assert defect["project_id"] == project_id
