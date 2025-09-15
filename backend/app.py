import os
from datetime import datetime
from flask import Flask, request, jsonify, abort
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import sessionmaker, declarative_base

DB_URL = os.getenv("SCHEDULE_DB_URL", "sqlite:///schedule.db")

engine = create_engine(DB_URL, connect_args={"check_same_thread": False} if DB_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    location = Column(String(120), nullable=True)
    color = Column(String(20), nullable=True)  # color for calendar / UI highlighting
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "location": self.location,
            "color": self.color,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

def create_app():
    app = Flask(__name__)
    CORS(app)

    Base.metadata.create_all(engine)

    @app.route('/api/health')
    def health():
        return {"status": "ok"}

    @app.route('/api/events', methods=['GET'])
    def list_events():
        session = SessionLocal()
        try:
            q = session.query(Event)
            # Filtering parameters
            start = request.args.get('start')
            end = request.args.get('end')
            keyword = request.args.get('q')
            if start:
                try:
                    start_dt = datetime.fromisoformat(start)
                    q = q.filter(Event.end_time >= start_dt)
                except ValueError:
                    abort(400, description='Invalid start parameter, expected ISO8601')
            if end:
                try:
                    end_dt = datetime.fromisoformat(end)
                    q = q.filter(Event.start_time <= end_dt)
                except ValueError:
                    abort(400, description='Invalid end parameter, expected ISO8601')
            if keyword:
                like = f"%{keyword}%"
                q = q.filter(Event.title.like(like) | Event.description.like(like))
            events = q.order_by(Event.start_time.asc()).all()
            return jsonify([e.to_dict() for e in events])
        finally:
            session.close()

    @app.route('/api/events/<int:event_id>', methods=['GET'])
    def get_event(event_id):
        session = SessionLocal()
        try:
            ev = session.get(Event, event_id)
            if not ev:
                abort(404, description='Event not found')
            return jsonify(ev.to_dict())
        finally:
            session.close()

    def parse_event_payload(data, partial=False):
        required = ['title', 'start_time', 'end_time']
        if not partial:
            for r in required:
                if r not in data:
                    abort(400, description=f'Missing field: {r}')
        title = data.get('title')
        if title is not None and len(title.strip()) == 0:
            abort(400, description='title cannot be empty')
        def to_dt(v, field):
            if v is None:
                return None
            try:
                return datetime.fromisoformat(v)
            except ValueError:
                abort(400, description=f'{field} format error, expected ISO8601')
        start_time = to_dt(data.get('start_time'), 'start_time')
        end_time = to_dt(data.get('end_time'), 'end_time')
        if start_time and end_time and end_time <= start_time:
            abort(400, description='end_time must be later than start_time')
        return {
            'title': title,
            'description': data.get('description'),
            'start_time': start_time,
            'end_time': end_time,
            'location': data.get('location'),
            'color': data.get('color'),
        }

    @app.route('/api/events', methods=['POST'])
    def create_event():
        session = SessionLocal()
        try:
            payload = request.get_json(force=True, silent=False)
            data = parse_event_payload(payload)
            ev = Event(**data)
            session.add(ev)
            session.commit()
            return jsonify(ev.to_dict()), 201
        finally:
            session.close()

    @app.route('/api/events/<int:event_id>', methods=['PUT', 'PATCH'])
    def update_event(event_id):
        session = SessionLocal()
        try:
            ev = session.get(Event, event_id)
            if not ev:
                abort(404, description='Event not found')
            payload = request.get_json(force=True, silent=False)
            data = parse_event_payload(payload, partial=True)
            for k, v in data.items():
                if v is not None:
                    setattr(ev, k, v)
            session.commit()
            return jsonify(ev.to_dict())
        finally:
            session.close()

    @app.route('/api/events/<int:event_id>', methods=['DELETE'])
    def delete_event(event_id):
        session = SessionLocal()
        try:
            ev = session.get(Event, event_id)
            if not ev:
                abort(404, description='Event not found')
            session.delete(ev)
            session.commit()
            return '', 204
        finally:
            session.close()

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({'error': 'bad_request', 'message': e.description}), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'not_found', 'message': e.description}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'error': 'server_error', 'message': 'Internal server error'}), 500

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
