from flask import Blueprint, redirect, request, flash, url_for, session, render_template
from app import db
from app.models import Task

tasks_bp = Blueprint('tasks', __name__)

@tasks_bp.route('/')
def view_tasks():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    # Get only tasks for the logged-in user
    user_id = session.get('user_id')
    tasks = Task.query.filter_by(user_id=user_id).all()
    return render_template('tasks.html', tasks=tasks)

@tasks_bp.route('/add', methods=["POST"])
def add_task():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    title = request.form.get('title')
    time = request.form.get('time')
    user_id = session.get('user_id')

    if not time or not time.strip():
        time = 'By Today'
    
    if title:
        new_task = Task(title=title,time=time, status='Pending', user_id=user_id)
        db.session.add(new_task)
        db.session.commit()
        flash('Task added successfully', 'success')
    
    return redirect(url_for('tasks.view_tasks'))

@tasks_bp.route('/toggle/<int:task_id>', methods=["POST"])
def toggle_status(task_id):
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    user_id = session.get('user_id')
    # Only allow toggling user's own tasks
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    
    if task:
        if task.status == 'Pending':
            task.status = 'Working'
        elif task.status == 'Working':
            task.status = 'Done'
        elif task.status =='Done':
            task.status = 'Done'
        else:
            task.status = 'Pending'
        db.session.commit()
    
    return redirect(url_for('tasks.view_tasks'))

@tasks_bp.route('/clear', methods=['POST'])
def clear_tasks():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    user_id = session.get('user_id')
    # Only delete tasks belonging to the logged-in user
    Task.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    flash('All tasks cleared!', 'info')
    return redirect(url_for('tasks.view_tasks'))