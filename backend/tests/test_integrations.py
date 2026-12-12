import json
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from studio.main import create_app
from studio.integrations import ollama_status

@pytest.mark.parametrize('payload,mode,enabled,models', [
    ({'models':[{'name':'qwen3.5:9b'},{'name':'mistral-small3.2:24b'}]}, 'local_online', True, ['qwen3.5:9b','mistral-small3.2:24b']),
    ({'models':[]}, 'local_no_models', False, []),
    ({'error':'invalid'}, 'local_offline', False, []),
])
def test_probe(payload, mode, enabled, models):
    with patch('studio.integrations.HTTPConnection') as conn:
        response = conn.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps(payload).encode()
        assert ollama_status() == {'engine':'ollama','enabled':enabled,'mode':mode,'models':models}
        conn.assert_called_once_with('127.0.0.1',11434,timeout=1.5)
        conn.return_value.request.assert_called_once_with('GET','/api/tags')
        conn.return_value.close.assert_called_once()

def test_offline():
    with patch('studio.integrations.HTTPConnection') as conn:
        conn.return_value.request.side_effect = ConnectionRefusedError()
        assert ollama_status()['mode'] == 'local_offline'
        conn.return_value.close.assert_called_once()

def test_integrations_endpoint(tmp_path):
    with patch('studio.main.ollama_status', return_value={'engine':'ollama','enabled':True,'mode':'local_online','models':['qwen3.5:9b']}):
        with TestClient(create_app(tmp_path)) as client:
            response = client.get('/api/integrations')
            assert response.status_code == 200
            items = response.json()
            assert items[0]['enabled'] and items[0]['models']==['qwen3.5:9b']
            assert all(not x['enabled'] for x in items[1:])
