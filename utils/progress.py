import os
import json
from pathlib import Path
from datetime import datetime

class ProgressTracker:
    def __init__(self):
        self.data_dir = Path(__file__).parent.parent / 'data' / 'progress'
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_file_path(self, user_id):
        return self.data_dir / f'{user_id}.json'
    
    def _load_data(self, user_id):
        file_path = self._get_file_path(user_id)
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {'courses': {}}
    
    def _save_data(self, user_id, data):
        file_path = self._get_file_path(user_id)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def get_progress(self, user_id, course_id=None):
        data = self._load_data(user_id)
        if course_id:
            return data['courses'].get(course_id, {'completed_lessons': [], 'current_lesson': None, 'attempts': {}})
        return data
    
    def update(self, user_id, course_id, lesson_id, completed=True):
        data = self._load_data(user_id)
        if course_id not in data['courses']:
            data['courses'][course_id] = {
                'completed_lessons': [],
                'current_lesson': None,
                'attempts': {}
            }
        
        course_data = data['courses'][course_id]
        
        if completed and lesson_id not in course_data['completed_lessons']:
            course_data['completed_lessons'].append(lesson_id)
        
        course_data['current_lesson'] = lesson_id
        course_data['last_updated'] = datetime.now().isoformat()
        
        if lesson_id not in course_data['attempts']:
            course_data['attempts'][lesson_id] = 0
        course_data['attempts'][lesson_id] += 1
        
        self._save_data(user_id, data)
    
    def get_lesson_attempts(self, user_id, course_id, lesson_id):
        data = self._load_data(user_id)
        course_data = data['courses'].get(course_id, {})
        return course_data.get('attempts', {}).get(lesson_id, 0)
