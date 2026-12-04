from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.core import config as app_config
from app.core.security import hash_password, verify_password
from app.db.seed import seed_default_users
from app.models.enums import ReportStatus
from app.models.report import Report
from app.models.user import User


@pytest.fixture
def client():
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
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def db_session(client):
    db = next(app.dependency_overrides[get_db]())
    yield db
    db.close()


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


def test_login_and_me(client, db_session):
    create_user(db_session, 'admin@bauvision.de', 'admin123', 'Admin Inspector')

    response = client.post(
        '/api/v1/auth/login',
        json={'email': 'admin@bauvision.de', 'password': 'admin123'},
    )

    assert response.status_code == 200
    body = response.json()
    assert 'access_token' in body
    assert body['token_type'] == 'bearer'

    headers = {'Authorization': f"Bearer {body['access_token']}"}
    me_response = client.get('/api/v1/auth/me', headers=headers)

    assert me_response.status_code == 200
    me_body = me_response.json()
    assert me_body['email'] == 'admin@bauvision.de'
    assert me_body['full_name'] == 'Admin Inspector'


def test_projects_require_auth_and_support_crud(client, db_session):
    user = create_user(db_session, 'project-user@bauvision.de', 'secret123', 'Projektprüfer')

    unauthenticated = client.get('/api/v1/projects')
    assert unauthenticated.status_code == 401

    login_response = client.post(
        '/api/v1/auth/login',
        json={'email': 'project-user@bauvision.de', 'password': 'secret123'},
    )
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    create_payload = {
        'name': 'Testprojekt',
        'client_name': 'Muster AG',
        'client_contact': 'Anna Beispiel',
        'site_street': 'Musterstraße 12',
        'site_zip': '10115',
        'site_city': 'Berlin',
        'site_country': 'Deutschland',
        'inspection_date': '2026-11-18',
        'notes': 'Erstes Testprojekt',
    }
    create_response = client.post('/api/v1/projects', json=create_payload, headers=headers)
    assert create_response.status_code == 201
    project = create_response.json()
    project_id = project['id']
    assert project['name'] == 'Testprojekt'
    assert project['created_by'] == str(user.id)

    list_response = client.get('/api/v1/projects', headers=headers)
    assert list_response.status_code == 200
    assert len(list_response.json()) >= 1

    detail_response = client.get(f'/api/v1/projects/{project_id}', headers=headers)
    assert detail_response.status_code == 200
    assert detail_response.json()['name'] == 'Testprojekt'

    patch_response = client.patch(
        f'/api/v1/projects/{project_id}',
        json={'name': 'Aktualisiertes Testprojekt'},
        headers=headers,
    )
    assert patch_response.status_code == 200
    assert patch_response.json()['name'] == 'Aktualisiertes Testprojekt'

    delete_response = client.delete(f'/api/v1/projects/{project_id}', headers=headers)
    assert delete_response.status_code == 200
    assert delete_response.json()['message'] == 'Projekt gelöscht'

    after_delete = client.get('/api/v1/projects', headers=headers)
    assert after_delete.status_code == 200
    assert after_delete.json() == []


def test_inspections_and_image_upload_flow(client, db_session):
    user = create_user(db_session, 'inspection-user@bauvision.de', 'secret456', 'Feldprüfer')

    login_response = client.post(
        '/api/v1/auth/login',
        json={'email': 'inspection-user@bauvision.de', 'password': 'secret456'},
    )
    headers = {'Authorization': f"Bearer {login_response.json()['access_token']}"}

    project_response = client.post(
        '/api/v1/projects',
        json={
            'name': 'Projekt Upload',
            'client_name': 'Upload AG',
            'client_contact': 'Tina Muster',
            'site_street': 'Hauptstraße 9',
            'site_zip': '20095',
            'site_city': 'Hamburg',
            'site_country': 'Deutschland',
            'inspection_date': '2026-11-25',
            'notes': 'Upload-Flow',
        },
        headers=headers,
    )
    project = project_response.json()
    project_id = project['id']

    inspection_response = client.post(f'/api/v1/projects/{project_id}/inspections', headers=headers)
    assert inspection_response.status_code == 201
    inspection = inspection_response.json()
    assert inspection['status'] == 'in_progress'
    assert inspection['project_id'] == project_id
    assert inspection['inspector_id'] == str(user.id)

    room_response = client.post(
        f"/api/v1/inspections/{inspection['id']}/rooms",
        headers=headers,
        data={'name': 'Raum 1', 'description': 'Eingangsbereich'},
    )
    assert room_response.status_code == 201
    room = room_response.json()
    assert room['name'] == 'Raum 1'

    upload_response = client.post(
        f"/api/v1/inspections/{inspection['id']}/images",
        headers=headers,
        files={'file': ('sample.png', b'fake-png-data', 'image/png')},
        data={'room_name': 'Raum 1', 'description': 'Mauerdefekt am Eingang'},
    )
    assert upload_response.status_code == 201
    image = upload_response.json()
    assert image['original_filename'] == 'sample.png'
    assert image['room_name'] == 'Raum 1'
    assert image['description'] == 'Mauerdefekt am Eingang'

    project_images = client.get(f'/api/v1/projects/{project_id}/images', headers=headers)
    assert project_images.status_code == 200
    assert len(project_images.json()) == 1

    file_response = client.get(f"/api/v1/images/{image['id']}/file", headers=headers)
    assert file_response.status_code == 200
    assert file_response.content == b'fake-png-data'


def test_project_deletion_removes_associated_files(client, db_session, monkeypatch, tmp_path):
    user = create_user(db_session, 'delete-user@bauvision.de', 'secret789', 'Löschprüfer')

    monkeypatch.setenv('UPLOAD_PATH', str(tmp_path))
    app_config.get_settings.cache_clear()

    login_response = client.post(
        '/api/v1/auth/login',
        json={'email': 'delete-user@bauvision.de', 'password': 'secret789'},
    )
    headers = {'Authorization': f"Bearer {login_response.json()['access_token']}"}

    project_response = client.post(
        '/api/v1/projects',
        json={
            'name': 'Projekt Löschung',
            'client_name': 'Lösch AG',
            'client_contact': 'Lina Lösch',
            'site_street': 'Schlossstraße 3',
            'site_zip': '30159',
            'site_city': 'Hannover',
            'site_country': 'Deutschland',
            'inspection_date': '2026-12-01',
            'notes': 'Projekt zur Löschung',
        },
        headers=headers,
    )
    project = project_response.json()
    project_id = project['id']

    inspection_response = client.post(f'/api/v1/projects/{project_id}/inspections', headers=headers)
    inspection_id = inspection_response.json()['id']

    upload_response = client.post(
        f"/api/v1/inspections/{inspection_id}/images",
        headers=headers,
        files={'file': ('delete-me.png', b'fake-image-data', 'image/png')},
        data={'room_name': 'Raum 1', 'description': 'Zu löschendes Bild'},
    )
    image = upload_response.json()
    image_path = tmp_path / 'images' / Path(image['file_path']).name
    assert image_path.exists()

    report_path = tmp_path / 'reports' / 'report-delete.pdf'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_bytes(b'%PDF-1.4\n...')
    db_session.add(
        Report(
            project_id=UUID(project_id),
            inspection_id=UUID(inspection_id),
            user_id=user.id,
            title='Löschen-Testbericht',
            status=ReportStatus.exported,
            pdf_path=str(report_path),
        )
    )
    db_session.commit()
    assert report_path.exists()

    delete_response = client.delete(f'/api/v1/projects/{project_id}', headers=headers)
    assert delete_response.status_code == 200
    assert delete_response.json()['message'] == 'Projekt gelöscht'
    assert client.get('/api/v1/projects', headers=headers).json() == []
    assert not image_path.exists()
    assert not report_path.exists()


def test_projects_are_isolated_between_users(client, db_session):
    admin = create_user(db_session, 'admin@bauvision.de', 'secret123', 'Admin Inspector')
    create_user(db_session, 'test@bauvision.de', 'secret456', 'Other Inspector')

    admin_login = client.post('/api/v1/auth/login', json={'email': 'admin@bauvision.de', 'password': 'secret123'})
    admin_headers = {'Authorization': f"Bearer {admin_login.json()['access_token']}"}

    created = client.post('/api/v1/projects', json={
        'name': 'Privates Admin-Projekt', 'client_name': 'Admin AG', 'client_contact': 'Anna Admin',
        'site_street': 'Adminstraße 1', 'site_zip': '10115', 'site_city': 'Berlin',
        'site_country': 'Deutschland', 'inspection_date': '2026-12-04', 'notes': 'Nur für admin sichtbar',
    }, headers=admin_headers)
    assert created.status_code == 201
    project = created.json()
    assert project['created_by'] == str(admin.id)

    other_login = client.post('/api/v1/auth/login', json={'email': 'test@bauvision.de', 'password': 'secret456'})
    other_headers = {'Authorization': f"Bearer {other_login.json()['access_token']}"}

    other_projects = client.get('/api/v1/projects', headers=other_headers)
    assert other_projects.status_code == 200
    assert other_projects.json() == []

    detail = client.get(f"/api/v1/projects/{project['id']}", headers=other_headers)
    assert detail.status_code == 404


def test_default_users_are_seeded_idempotently(db_session):
    admin, test_user = seed_default_users(db_session)
    seed_default_users(db_session)

    assert admin.email == 'admin@bauvision.de'
    assert test_user.email == 'test@bauvision.de'
    assert test_user.full_name == 'Test Nutzer'
    assert verify_password('test123', test_user.password_hash)

    matching = db_session.query(User).filter(User.email.in_(
        ['admin@bauvision.de', 'test@bauvision.de']
    )).all()
    assert len(matching) == 2
