import pytest
import mysql.connector
import os

from app import app

# --------------------
# TEST DATABASE SETUP
# --------------------

TEST_DB = "test_flask_auth"

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "flaskuser",
    "password": "password123"
}

def init_test_db():
    # connect to MySQL without selecting a database
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # create the test database
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {TEST_DB}")

    cursor.close()
    conn.close()

    # connect to the test database
    conn = mysql.connector.connect(
        **DB_CONFIG,
        database=TEST_DB
    )

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


# --------------------
# TESTING ROUTES
# --------------------

@pytest.fixture
def client(monkeypatch):

    # override database connection for testing
    def test_get_db():
        return mysql.connector.connect(
            **DB_CONFIG,
            database=TEST_DB
        )

    monkeypatch.setattr("app.get_db_connection", test_get_db)

    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret'

    init_test_db()

    with app.test_client() as client:
        yield client

    # clean up test database
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    cursor.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")

    cursor.close()
    conn.close()


# --------------------
# TEST CASES
# --------------------

def test_home_redirect(client):
    response = client.get('/')

    assert response.status_code == 302
    assert response.location.endswith('/login')


def test_login_page(client):
    response = client.get('/login')

    assert response.status_code == 200
    assert b'html' in response.data.lower()


def test_signup_page(client):
    response = client.get('/signup')

    assert response.status_code == 200
    assert b'html' in response.data.lower()