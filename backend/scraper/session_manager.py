from datetime import datetime, timedelta
from collections import defaultdict
import uuid
from config import settings

class SessionManager:
    def __init__(self):
        self.sessions = defaultdict(lambda: {
            'questions': [],
            'created_at': datetime.now(),
            'last_accessed': datetime.now()
        })
        self.max_questions = settings.SESSION_HISTORY_LENGTH  # Configurable
        self.session_timeout = timedelta(hours=2)  # 2 hour timeout
    
    def add_question(self, session_id: str, question: str):
        session = self.sessions[session_id]
        session['questions'].append({
            'question': question,
            'timestamp': datetime.now()
        })
        if len(session['questions']) > self.max_questions:
            session['questions'] = session['questions'][-self.max_questions:]
        session['last_accessed'] = datetime.now()
    
    def get_question_history(self, session_id: str) -> list:
        session = self.sessions[session_id]
        return [q['question'] for q in session['questions']]
    
    def cleanup_expired_sessions(self):
        current_time = datetime.now()
        expired_sessions = [
            sid for sid, session in self.sessions.items()
            if current_time - session['last_accessed'] > self.session_timeout
        ]
        for sid in expired_sessions:
            del self.sessions[sid]
    
    def generate_session_id(self) -> str:
        return str(uuid.uuid4())

session_manager = SessionManager() 