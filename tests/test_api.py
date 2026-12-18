import os, tempfile, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
# Import after assigning isolated database path
fd, path = tempfile.mkstemp(suffix='.db'); os.close(fd)
os.environ['DATABASE_PATH'] = path
from app.main import app
client = TestClient(app)
def test_health():
 r=client.get('/api/health'); assert r.status_code==200 and r.json()['status']=='ok'
def test_seeded_residents_and_insights():
 assert len(client.get('/api/residents').json()) >= 8
 assert len(client.get('/api/insights').json()) >= 1
def test_task_create_and_update():
 r=client.post('/api/tasks',json={'title':'Test follow-up task','resident':'Evelyn Carter','team':'Nursing','priority':'High','due':'Today'}); assert r.status_code==200
 tid=r.json()['id']; assert client.patch(f'/api/tasks/{tid}',json={'status':'Done'}).json()['ok'] is True
def test_handover():
 r=client.post('/api/handover',json={'shift':'Evening','notes':'Arthur ate half of lunch.'}); assert 'handover summary' in r.json()['summary']
