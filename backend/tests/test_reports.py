from io import BytesIO
from uuid import uuid4

from PIL import Image
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User


def build_test_client():
    engine = create_engine(
        'sqlite://',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    return client


def create_user(db: Session, email: str, password: str, full_name: str = 'Test User') -> User:
    user = User(
        id=uuid4(),
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        role='inspector',
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_report_generation_creates_pdf_and_streams_download():
    client = build_test_client()
    db = next(app.dependency_overrides[get_db]())
    user = create_user(db, 'report-user@bauvision.de', 'report123', 'Berichtsprüfer')

    login_response = client.post(
        '/api/v1/auth/login',
        json={'email': 'report-user@bauvision.de', 'password': 'report123'},
    )
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    project_response = client.post(
        '/api/v1/projects',
        json={
            'name': 'Berichtstestprojekt',
            'client_name': 'Müller Bau GmbH',
            'client_contact': 'Verena Prüfer',
            'site_street': 'Baumweg 7',
            'site_zip': '33098',
            'site_city': 'Paderborn',
            'site_country': 'Deutschland',
            'inspection_date': '2026-12-10',
            'notes': 'Testprojekt für PDF-Bericht',
        },
        headers=headers,
    )
    project = project_response.json()
    project_id = project['id']

    inspection_response = client.post(f'/api/v1/projects/{project_id}/inspections', headers=headers)
    inspection = inspection_response.json()

    image_buffer = BytesIO()
    Image.new('RGB', (128, 128), color='white').save(image_buffer, format='PNG')
    upload_response = client.post(
        f"/api/v1/inspections/{inspection['id']}/images",
        headers=headers,
        files={'file': ('defect.png', image_buffer.getvalue(), 'image/png')},
        data={'room_name': 'Raum 1', 'description': 'Fassade mit Riss'},
    )
    image = upload_response.json()

    defect_response = client.post(
        f"/api/v1/images/{image['id']}/confirm-defect",
        headers=headers,
        json={
            'accepted': True,
            'observation': {
                'category': 'Fassade',
                'description': 'Riss entlang der Balkonfront',
                'visible_features': ['Längsriss', 'Feuchtigkeit'],
                'confidence': 0.92,
                'uncertainty_note': 'Visuell klar erkennbar',
                'requires_physical_inspection': True,
            },
        },
    )
    assert defect_response.status_code == 201

    report_response = client.post(f'/api/v1/projects/{project_id}/reports', headers=headers)
    assert report_response.status_code == 201
    report = report_response.json()
    assert report['project_id'] == project_id
    assert report['status'] == 'exported'
    assert report['pdf_path']

    preview_response = client.get(f"/api/v1/reports/{report['id']}/preview", headers=headers)
    assert preview_response.status_code == 200
    assert preview_response.headers['content-type'].startswith('application/pdf')
    assert 'inline' in preview_response.headers.get('content-disposition', '').lower()
    assert preview_response.content.startswith(b'%PDF')

    downloads_response = client.get(f"/api/v1/reports/{report['id']}/download", headers=headers)
    assert downloads_response.status_code == 200
    assert downloads_response.headers['content-type'].startswith('application/pdf')
    assert 'attachment' in downloads_response.headers.get('content-disposition', '').lower()
    assert downloads_response.content.startswith(b'%PDF')

    app.dependency_overrides.clear()
    db.close()
