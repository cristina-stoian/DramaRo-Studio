from fastapi.testclient import TestClient
from studio.main import create_app
import pytest

@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path)) as c: yield c

def make_episode(c):
    s=c.post('/api/series',json={'title':'Soția de 30 de zile','genre':'Romantism'}).json()
    season=c.post(f"/api/series/{s['id']}/seasons",json={'number':1}).json()
    ep=c.post(f"/api/seasons/{season['id']}/episodes",json={'number':1,'title':'Contractul','script':'Dialog','premium':False}).json()
    return s,season,ep

def test_empty_and_persistence(tmp_path):
    with TestClient(create_app(tmp_path)) as c:
        assert c.get('/api/dashboard').json()['series']==0
        s,_,_=make_episode(c)
        assert c.get('/api/dashboard').json()['episodes']==1
    with TestClient(create_app(tmp_path)) as c:
        assert c.get('/api/series').json()[0]['title']==s['title']
        assert c.get('/api/episodes').json()[0]['script']=='Dialog'

def test_edit_and_validation(client):
    s,se,ep=make_episode(client)
    assert client.put(f"/api/series/{s['id']}",json={'title':'Nou','genre':'Dramă'}).status_code==200
    assert client.put(f"/api/episodes/{ep['id']}",json={'number':1,'title':'Nou','premium':True}).json()['premium']==1
    assert client.post(f"/api/series/{s['id']}/seasons",json={'number':1}).status_code==409
    assert client.post('/api/series',json={'title':'   '}).status_code==422
    assert client.post('/api/series/999/seasons',json={'number':1}).status_code==404

def test_characters_and_media(client):
    s,_,_=make_episode(client)
    c=client.post(f"/api/series/{s['id']}/characters",json={'name':'Ana','voice_notes':'Calmă'}).json()
    r=client.post('/api/media',data={'character_id':c['id'],'role':'reference'},files={'file':('../../ana.png',b'\x89PNG\r\n\x1a\nexample','image/png')})
    assert r.status_code==201
    m=r.json(); assert m['name']=='ana.png' and m['series_id']==s['id'] and '/' not in m['stored_name']
    assert client.get(f"/api/media/{m['id']}/file").content.startswith(b'\x89PNG')
    assert client.post('/api/media',files={'file':('evil.html',b'<html>','text/html')}).status_code==415
    assert client.post('/api/media',data={'role':'reference'},files={'file':('x.mp4',b'video','video/mp4')}).status_code==422

def test_approval_and_publication(client):
    s,_,ep=make_episode(client); eid=ep['id']; p=f'/api/episodes/{eid}'
    assert client.post(p+'/publish').status_code==409
    assert client.put(p+'/status',json={'status':'approved'}).status_code==409
    assert client.put(p+'/status',json={'status':'review'}).status_code==200
    assert client.put(p+'/status',json={'status':'approved'}).status_code==409
    assert client.post('/api/media',data={'episode_id':eid,'role':'final_video'},files={'file':('final.mp4',b'\x00\x00\x00\x18ftypmp42','video/mp4')}).status_code==201
    assert client.put(p+'/status',json={'status':'approved'}).status_code==200
    assert client.put(p,json={'number':1,'title':'Edit'}).status_code==409
    assert client.post(p+'/publish').status_code==200
    exported=client.get('/api/catalog/export').json()
    assert exported['mode']=='local_export_not_public' and exported['episodes'][0]['id']==eid
    assert client.post(p+'/unpublish').status_code==200
    assert client.get('/api/catalog/export').json()['episodes']==[]

def test_costs_and_jobs(client, monkeypatch):
    monkeypatch.setattr('studio.main.ollama_status', lambda: {'engine':'ollama','enabled':False,'mode':'local_offline','models':[]})
    s,_,ep=make_episode(client)
    assert client.post('/api/costs',json={'episode_id':ep['id'],'category':'GPU','cents':1250}).json()['series_id']==s['id']
    assert client.get('/api/dashboard').json()['cost_cents']==1250
    assert client.post('/api/costs',json={'category':'GPU','cents':-1}).status_code==422
    j=client.post('/api/jobs',json={'episode_id':ep['id'],'engine':'wan','prompt':'A cinematic scene'})
    assert j.status_code==201 and j.json()['status']=='draft'
    assert all(not x['enabled'] for x in client.get('/api/integrations').json())

def test_local_origin_guard(client):
    assert client.get('/api/health',headers={'Origin':'https://external.example'}).status_code==403
    assert client.get('/api/health',headers={'Origin':'http://127.0.0.1:5173'}).status_code==200
