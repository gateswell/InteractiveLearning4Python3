import os
import json
from pathlib import Path

class CourseLoader:
    def __init__(self):
        self.courses_dir = Path(__file__).parent.parent / 'courses'
    
    def list_courses(self):
        courses = []
        for json_file in self.courses_dir.glob('*.json'):
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                courses.append({
                    'id': data.get('id', json_file.stem),
                    'title': data.get('title', ''),
                    'description': data.get('description', ''),
                    'level': data.get('level', 'beginner'),
                    'lesson_count': len(data.get('lessons', []))
                })
        return courses
    
    def load_course(self, course_id):
        course_file = self.courses_dir / f'{course_id}.json'
        if not course_file.exists():
            return None
        with open(course_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_lesson(self, course_id, lesson_id):
        course = self.load_course(course_id)
        if not course:
            return None
        for lesson in course.get('lessons', []):
            if lesson.get('id') == lesson_id:
                return lesson
        return None
