import json
from app import create_app, SessionLocal, Event
from datetime import datetime, timedelta

app = create_app()
client = app.test_client()

def test_crud_flow():
    start = datetime.utcnow()
    end = start + timedelta(hours=1)
    payload = {
        'title': 'Unit Test Event',
        'start_time': start.isoformat(),
        'end_time': end.isoformat(),
        'description': 'Description',
        'location': 'Online',
        'color': '#ff0000'
    }

    # create
    r = client.post('/api/events', data=json.dumps(payload), content_type='application/json')
    assert r.status_code == 201, r.data
    data = r.get_json()
    event_id = data['id']

    # list
    r = client.get('/api/events?q=Unit')
    assert r.status_code == 200
    lst = r.get_json()
    assert any(e['id'] == event_id for e in lst)

    # update
    r = client.patch(f'/api/events/{event_id}', data=json.dumps({'title': 'Updated Title'}), content_type='application/json')
    assert r.status_code == 200
    assert r.get_json()['title'] == 'Updated Title'

    # delete
    r = client.delete(f'/api/events/{event_id}')
    assert r.status_code == 204

    # confirm deletion
    r = client.get(f'/api/events/{event_id}')
    assert r.status_code == 404

if __name__ == '__main__':
    test_crud_flow()
    print('All tests passed')
