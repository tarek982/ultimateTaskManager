from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ultimate_tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), default='عام')
    priority = db.Column(db.String(20), default='متوسطة')
    due_date = db.Column(db.String(20), nullable=True) # تاريخ الاستحقاق
    status = db.Column(db.Integer, default=0)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    # تحويل الكائن إلى قاموس (Dictionary) لتسهيل إرساله كـ JSON
    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'category': self.category,
            'priority': self.priority,
            'due_date': self.due_date,
            'status': self.status
        }

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

# --- API Routes ---

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.order_by(Task.date_created.desc()).all()
    return jsonify([task.to_dict() for task in tasks])

@app.route('/api/tasks', methods=['POST'])
def add_task():
    data = request.json
    new_task = Task(
        content=data['content'],
        category=data['category'],
        priority=data['priority'],
        due_date=data['due_date']
    )
    db.session.add(new_task)
    db.session.commit()
    return jsonify(new_task.to_dict()), 201

@app.route('/api/tasks/<int:id>', methods=['PUT'])
def toggle_task(id):
    task = Task.query.get_or_404(id)
    task.status = 1 if task.status == 0 else 0
    db.session.commit()
    return jsonify(task.to_dict())

@app.route('/api/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Task deleted'})

if __name__ == "__main__":
    app.run(debug=True)