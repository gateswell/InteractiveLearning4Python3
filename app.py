from flask import Flask, render_template, request, jsonify, session
import uuid
import os
import json

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

from engine.executor import CodeExecutor
from engine.validator import ResultValidator
from engine.exercise_generator import ExerciseGenerator
from courses.loader import CourseLoader
from utils.progress import ProgressTracker

executor = CodeExecutor()
validator = ResultValidator()
exercise_gen = ExerciseGenerator()
course_loader = CourseLoader()
progress = ProgressTracker()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/course/<course_id>')
def course(course_id):
    course_data = course_loader.load_course(course_id)
    if not course_data:
        return render_template('404.html'), 404
    return render_template('course.html', course=course_data)

@app.route('/api/courses')
def list_courses():
    courses = course_loader.list_courses()
    return jsonify(courses)

@app.route('/api/course/<course_id>/lesson/<lesson_id>')
def get_lesson(course_id, lesson_id):
    lesson = course_loader.get_lesson(course_id, lesson_id)
    if not lesson:
        return jsonify({'error': 'Lesson not found'}), 404
    return jsonify(lesson)

@app.route('/api/course/<course_id>/progress')
def get_progress(course_id):
    user_id = session.get('user_id')
    if not user_id:
        user_id = str(uuid.uuid4())
        session['user_id'] = user_id
    progress_data = progress.get_progress(user_id, course_id)
    return jsonify(progress_data)

@app.route('/api/execute', methods=['POST'])
def execute_code():
    data = request.json
    code = data.get('code', '')
    expected = data.get('expected', None)
    validation_type = data.get('validation_type', 'output')
    
    result = executor.execute(code)
    
    if result['error']:
        return jsonify({
            'success': False,
            'output': result['output'],
            'error': result['error'],
            'error_type': result.get('error_type', 'syntax_error'),
            'hint': _generate_syntax_hint(result['error'])
        })
    
    if expected is not None:
        is_correct = validator.check(result['output'], expected, validation_type)
        return jsonify({
            'success': is_correct,
            'output': result['output'],
            'error': None,
            'is_correct': is_correct
        })
    
    return jsonify({
        'success': True,
        'output': result['output'],
        'error': None
    })

@app.route('/api/exercise/generate', methods=['POST'])
def generate_exercise():
    data = request.json
    topic = data.get('topic', '')
    difficulty = data.get('difficulty', 'easy')
    previous_attempts = data.get('attempts', 0)
    
    exercise = exercise_gen.generate(topic, difficulty, previous_attempts)
    return jsonify(exercise)

@app.route('/api/progress/save', methods=['POST'])
def save_progress():
    data = request.json
    user_id = session.get('user_id')
    if not user_id:
        user_id = str(uuid.uuid4())
        session['user_id'] = user_id
    
    course_id = data.get('course_id')
    lesson_id = data.get('lesson_id')
    completed = data.get('completed', True)
    
    progress.update(user_id, course_id, lesson_id, completed)
    return jsonify({'status': 'ok'})

def _generate_syntax_hint(error_msg):
    hints = {
        'SyntaxError': '检查语法：括号是否匹配、冒号是否遗漏、缩进是否正确',
        'IndentationError': 'Python使用缩进来组织代码块，请检查缩进是否一致（建议使用4个空格）',
        'NameError': '变量名未定义，检查是否拼写错误或未先定义就使用',
        'TypeError': '类型错误，检查操作的数据类型是否兼容',
        'ValueError': '值错误，检查传入的值是否符合要求',
        'IndexError': '索引错误，检查是否访问了不存在的索引位置',
        'KeyError': '键错误，检查字典中是否存在该键',
    }
    for error_type, hint in hints.items():
        if error_type in error_msg:
            return hint
    return '仔细检查代码，查看错误信息中的具体行号'

if __name__ == '__main__':
    os.makedirs('data/progress', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
