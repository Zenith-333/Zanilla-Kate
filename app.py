from flask import Flask, jsonify, request, render_template_string, redirect, url_for
import sqlite3

app = Flask(__name__)
DATABASE = 'students.db'

# ── SHARED CSS STYLE ──────────────────────────────────────────────────────────
BASE_STYLE = """
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;0,800;1,700&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --rose:       #f43f75;
    --rose-light: #fce7ef;
    --rose-mid:   #fb7aa8;
    --blush:      #fdf2f6;
    --petal:      #fde8f0;
    --mauve:      #c2647a;
    --deep:       #7a2040;
    --lavender:   #e8d5f5;
    --lav-dark:   #9b59b6;
    --gold:       #f5c842;
    --cream:      #fffaf8;
    --text:       #3b1a28;
    --text-mid:   #7a4d5c;
    --text-light: #b08898;
    --border:     #f5d6e2;
    --white:      #ffffff;
    --shadow:     rgba(244,63,117,0.12);
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'DM Sans', sans-serif;
    background: var(--blush);
    min-height: 100vh;
    padding: 30px 20px 60px;
    position: relative;
    overflow-x: hidden;
  }

  /* ── DECORATIVE BG ── */
  body::before {
    content: '';
    position: fixed;
    top: -120px; right: -120px;
    width: 420px; height: 420px;
    background: radial-gradient(circle, #fbc8de 0%, transparent 70%);
    pointer-events: none; z-index: 0;
  }
  body::after {
    content: '';
    position: fixed;
    bottom: -100px; left: -100px;
    width: 360px; height: 360px;
    background: radial-gradient(circle, var(--lavender) 0%, transparent 70%);
    pointer-events: none; z-index: 0;
  }

  .container {
    max-width: 900px;
    margin: 0 auto;
    position: relative;
    z-index: 1;
  }

  /* ── FLOATING PETALS ── */
  .petal-strip {
    text-align: center;
    font-size: 1.1rem;
    letter-spacing: 6px;
    color: var(--rose-mid);
    margin-bottom: 8px;
    opacity: 0.6;
  }

  /* ── HEADER ── */
  .header {
    background: linear-gradient(135deg, #f43f75 0%, #fb7aa8 45%, #c084fc 100%);
    color: white;
    border-radius: 24px;
    padding: 28px 36px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    gap: 18px;
    box-shadow: 0 8px 32px rgba(244,63,117,0.35), inset 0 1px 0 rgba(255,255,255,0.2);
    position: relative;
    overflow: hidden;
  }
  .header::before {
    content: '✿ ✾ ✿';
    position: absolute;
    right: 28px; top: 50%;
    transform: translateY(-50%);
    font-size: 2.2rem;
    opacity: 0.15;
    letter-spacing: 8px;
  }
  .header-icon {
    font-size: 2.8rem;
    background: rgba(255,255,255,0.18);
    width: 64px; height: 64px;
    border-radius: 18px;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
    backdrop-filter: blur(4px);
    border: 1px solid rgba(255,255,255,0.25);
  }
  .header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 1.75rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    text-shadow: 0 2px 8px rgba(0,0,0,0.12);
  }
  .header p {
    font-size: 0.88rem;
    opacity: 0.82;
    margin-top: 3px;
    font-weight: 300;
  }

  /* ── NAV LINKS ── */
  .nav {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 22px;
  }
  .nav a {
    background: var(--white);
    color: var(--rose);
    text-decoration: none;
    padding: 8px 20px;
    border-radius: 999px;
    font-weight: 600;
    font-size: 0.85rem;
    border: 2px solid var(--border);
    transition: all 0.2s;
    box-shadow: 0 2px 8px var(--shadow);
  }
  .nav a:hover {
    background: var(--rose);
    color: white;
    border-color: var(--rose);
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(244,63,117,0.3);
  }
  .nav a.active {
    background: linear-gradient(135deg, var(--rose), var(--rose-mid));
    color: white;
    border-color: transparent;
    box-shadow: 0 4px 14px rgba(244,63,117,0.3);
  }

  /* ── CARD ── */
  .card {
    background: var(--white);
    border-radius: 20px;
    padding: 28px 32px;
    box-shadow: 0 4px 20px var(--shadow), 0 1px 0 var(--border);
    margin-bottom: 22px;
    border: 1px solid var(--border);
    position: relative;
    overflow: hidden;
  }
  .card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--rose), var(--rose-mid), #c084fc);
  }
  .card h2 {
    font-family: 'Playfair Display', serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--deep);
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  /* ── TABLE ── */
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.92rem;
  }
  thead tr {
    background: linear-gradient(135deg, #f43f75, #fb7aa8);
    color: white;
  }
  thead th {
    padding: 13px 16px;
    text-align: left;
    font-weight: 600;
    font-size: 0.82rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }
  thead th:first-child { border-radius: 12px 0 0 12px; }
  thead th:last-child  { border-radius: 0 12px 12px 0; }
  tbody tr { border-bottom: 1px solid var(--petal); transition: background 0.15s; }
  tbody tr:hover { background: var(--rose-light); }
  tbody td { padding: 12px 16px; color: var(--text-mid); }
  tbody td strong { color: var(--text); }

  /* ── BADGES ── */
  .badge {
    display: inline-flex; align-items: center; gap: 4px;
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
  }
  .badge-pass { background: #dcfce7; color: #15803d; }
  .badge-fail { background: var(--rose-light); color: var(--rose); }

  /* ── ACTION LINKS ── */
  .action-edit, .action-delete {
    text-decoration: none;
    font-size: 0.8rem;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 999px;
    margin-right: 4px;
    transition: all 0.18s;
    display: inline-block;
  }
  .action-edit   { background: var(--lavender); color: var(--lav-dark); }
  .action-delete { background: var(--rose-light); color: var(--rose); }
  .action-edit:hover   { background: var(--lav-dark); color: white; transform: translateY(-1px); }
  .action-delete:hover { background: var(--rose); color: white; transform: translateY(-1px); }

  /* ── FORM ── */
  .form-group { margin-bottom: 20px; }
  .form-group label {
    display: block;
    font-weight: 600;
    color: var(--text);
    margin-bottom: 7px;
    font-size: 0.88rem;
  }
  .form-group input {
    width: 100%;
    padding: 11px 16px;
    border: 2px solid var(--border);
    border-radius: 12px;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.95rem;
    color: var(--text);
    background: var(--cream);
    transition: border 0.2s, box-shadow 0.2s;
    outline: none;
  }
  .form-group input::placeholder { color: var(--text-light); }
  .form-group input:focus {
    border-color: var(--rose-mid);
    box-shadow: 0 0 0 3px rgba(244,63,117,0.12);
    background: white;
  }

  /* ── BUTTONS ── */
  .btn {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 11px 26px;
    border-radius: 999px;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.92rem;
    font-weight: 600;
    cursor: pointer;
    border: none;
    text-decoration: none;
    transition: all 0.2s;
  }
  .btn-primary {
    background: linear-gradient(135deg, var(--rose), var(--rose-mid));
    color: white;
    box-shadow: 0 4px 16px rgba(244,63,117,0.35);
  }
  .btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(244,63,117,0.4);
  }
  .btn-secondary {
    background: var(--petal);
    color: var(--mauve);
    margin-left: 10px;
    border: 2px solid var(--border);
  }
  .btn-secondary:hover { background: var(--border); transform: translateY(-1px); }

  /* ── STAT CARDS ── */
  .stat-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 14px;
    margin-bottom: 22px;
  }
  .stat-card {
    border-radius: 18px;
    padding: 22px 18px;
    text-align: center;
    color: white;
    font-weight: 700;
    position: relative;
    overflow: hidden;
    box-shadow: 0 6px 20px rgba(0,0,0,0.12);
  }
  .stat-card::after {
    content: '';
    position: absolute;
    top: -20px; right: -20px;
    width: 80px; height: 80px;
    background: rgba(255,255,255,0.1);
    border-radius: 50%;
  }
  .stat-card .stat-num  { font-family: 'Playfair Display', serif; font-size: 2.2rem; font-weight: 800; line-height: 1; }
  .stat-card .stat-lbl  { font-size: 0.78rem; opacity: 0.88; margin-top: 5px; font-weight: 400; }
  .stat-card .stat-icon { font-size: 1.5rem; margin-bottom: 4px; }

  .stat-pink   { background: linear-gradient(135deg, #f43f75, #fb7aa8); }
  .stat-green  { background: linear-gradient(135deg, #10b981, #34d399); }
  .stat-red    { background: linear-gradient(135deg, #f97316, #fb923c); }
  .stat-purple { background: linear-gradient(135deg, #a855f7, #c084fc); }

  /* ── EMPTY STATE ── */
  .empty-state {
    text-align: center;
    padding: 48px 20px;
    color: var(--text-light);
  }
  .empty-state .empty-icon { font-size: 3rem; margin-bottom: 12px; }
  .empty-state p { font-size: 1rem; }
  .empty-state a { color: var(--rose); font-weight: 600; text-decoration: none; }

  /* ── DIVIDER ── */
  .divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border), transparent);
    margin: 20px 0;
  }

  /* ── ANIMATIONS ── */
  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
  }
  .card, .stat-card, .header {
    animation: fadeUp 0.4s ease both;
  }
  .stat-card:nth-child(1) { animation-delay: 0.05s; }
  .stat-card:nth-child(2) { animation-delay: 0.10s; }
  .stat-card:nth-child(3) { animation-delay: 0.15s; }
  .stat-card:nth-child(4) { animation-delay: 0.20s; }
</style>
"""

# ── DATABASE HELPERS ──────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            name    TEXT    NOT NULL,
            grade   INTEGER NOT NULL,
            section TEXT    NOT NULL
        )
    ''')
    conn.commit()
    count = conn.execute('SELECT COUNT(*) FROM students').fetchone()[0]
    if count == 0:
        conn.executemany(
            'INSERT INTO students (name, grade, section) VALUES (?, ?, ?)',
            [('Zanilla Kate', 92, 'Zechariah'),
             ('Maria Santos',  88, 'Zechariah'),
             ('Ana Reyes',     74, 'Zion')]
        )
        conn.commit()
    conn.close()

init_db()

def student_to_dict(row):
    grade = row['grade']
    return {
        'id': row['id'], 'name': row['name'],
        'grade': grade, 'section': row['section'],
        'remarks': 'Pass' if grade >= 75 else 'Fail'
    }

# ── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return redirect(url_for('list_students'))


@app.route('/students')
def list_students():
    conn = get_db()
    students = conn.execute('SELECT * FROM students').fetchall()
    total  = len(students)
    passed = sum(1 for s in students if s['grade'] >= 75)
    failed = total - passed
    avg    = round(sum(s['grade'] for s in students) / total, 1) if total else 0
    conn.close()

    html = BASE_STYLE + """
    <div class="container">

      <div class="petal-strip">✿ ✾ ✿ ❀ ✿ ✾ ✿</div>

      <div class="header">
        <div class="header-icon">🌸</div>
        <div>
          <h1>Zanilla Kate's Grade System</h1>
          <p>Beautifully manage student records ✨</p>
        </div>
      </div>

      <div class="nav">
        <a href="/students" class="active">🌷 All Students</a>
        <a href="/add_student_form">🌸 Add Student</a>
        <a href="/api/students">🔗 JSON API</a>
        <a href="/api/summary">📊 Summary API</a>
      </div>

      <div class="stat-grid">
        <div class="stat-card stat-pink">
          <div class="stat-icon">👩‍🎓</div>
          <div class="stat-num">{{ total }}</div>
          <div class="stat-lbl">Total Students</div>
        </div>
        <div class="stat-card stat-green">
          <div class="stat-icon">🌟</div>
          <div class="stat-num">{{ passed }}</div>
          <div class="stat-lbl">Passed</div>
        </div>
        <div class="stat-card stat-red">
          <div class="stat-icon">💔</div>
          <div class="stat-num">{{ failed }}</div>
          <div class="stat-lbl">Failed</div>
        </div>
        <div class="stat-card stat-purple">
          <div class="stat-icon">✨</div>
          <div class="stat-num">{{ avg }}</div>
          <div class="stat-lbl">Class Average</div>
        </div>
      </div>

      <div class="card">
        <h2>🌸 Student Records</h2>
        {% if students %}
        <table>
          <thead>
            <tr>
              <th>ID</th><th>Name</th><th>Grade</th><th>Section</th><th>Remarks</th><th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {% for s in students %}
            {% set remarks = "Pass" if s['grade'] >= 75 else "Fail" %}
            <tr>
              <td><strong>#{{ s['id'] }}</strong></td>
              <td><strong>{{ s['name'] }}</strong></td>
              <td><strong>{{ s['grade'] }}</strong></td>
              <td>{{ s['section'] }}</td>
              <td>
                <span class="badge {{ 'badge-pass' if remarks == 'Pass' else 'badge-fail' }}">
                  {{ '🌟' if remarks == 'Pass' else '💔' }} {{ remarks }}
                </span>
              </td>
              <td>
                <a href="/edit_student/{{ s['id'] }}" class="action-edit">✏️ Edit</a>
                <a href="/delete_student/{{ s['id'] }}" class="action-delete"
                   onclick="return confirm('Remove {{ s[\\'name\\'] }} from records?')">🗑️ Delete</a>
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
        {% else %}
        <div class="empty-state">
          <div class="empty-icon">🌸</div>
          <p>No students yet. <a href="/add_student_form">Add the first one!</a></p>
        </div>
        {% endif %}
      </div>

    </div>
    """
    return render_template_string(html, students=students,
                                  total=total, passed=passed, failed=failed, avg=avg)


@app.route('/add_student_form')
def add_student_form():
    html = BASE_STYLE + """
    <div class="container">
      <div class="petal-strip">✿ ✾ ✿ ❀ ✿ ✾ ✿</div>
      <div class="header">
        <div class="header-icon">🌷</div>
        <div>
          <h1>Add New Student</h1>
          <p>Fill in the details below ✨</p>
        </div>
      </div>
      <div class="nav">
        <a href="/students">🌷 All Students</a>
        <a href="/add_student_form" class="active">🌸 Add Student</a>
      </div>
      <div class="card">
        <h2>🌸 Student Information</h2>
        <form action="/add_student" method="POST">
          <div class="form-group">
            <label>👤 Full Name</label>
            <input type="text" name="name" placeholder="e.g. Zanilla Kate" autofocus required>
          </div>
          <div class="form-group">
            <label>📊 Grade (0–100)</label>
            <input type="number" name="grade" placeholder="e.g. 92" min="0" max="100" required>
          </div>
          <div class="form-group">
            <label>🏫 Section</label>
            <input type="text" name="section" placeholder="e.g. Zechariah" required>
          </div>
          <div class="divider"></div>
          <button type="submit" class="btn btn-primary">💾 Save Student</button>
          <a href="/students" class="btn btn-secondary">Cancel</a>
        </form>
      </div>
    </div>
    """
    return render_template_string(html)


@app.route('/add_student', methods=['POST'])
def add_student():
    name    = request.form.get('name', '').strip()
    section = request.form.get('section', '').strip()
    try:
        grade = int(request.form.get('grade', ''))
    except ValueError:
        return jsonify({'error': 'Grade must be a number'}), 400
    if not name or not section:
        return jsonify({'error': 'Name and section are required'}), 400
    if grade < 0 or grade > 100:
        return jsonify({'error': 'Grade must be between 0 and 100'}), 400
    conn = get_db()
    conn.execute('INSERT INTO students (name, grade, section) VALUES (?, ?, ?)',
                 (name, grade, section))
    conn.commit()
    conn.close()
    return redirect(url_for('list_students'))


@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    conn = get_db()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    if not student:
        conn.close()
        return 'Student not found', 404

    if request.method == 'POST':
        name    = request.form.get('name', '').strip()
        section = request.form.get('section', '').strip()
        try:
            grade = int(request.form.get('grade', ''))
        except ValueError:
            conn.close()
            return jsonify({'error': 'Grade must be a number'}), 400
        if grade < 0 or grade > 100:
            conn.close()
            return jsonify({'error': 'Grade must be between 0 and 100'}), 400
        conn.execute('UPDATE students SET name=?, grade=?, section=? WHERE id=?',
                     (name, grade, section, id))
        conn.commit()
        conn.close()
        return redirect(url_for('list_students'))

    conn.close()
    html = BASE_STYLE + """
    <div class="container">
      <div class="petal-strip">✿ ✾ ✿ ❀ ✿ ✾ ✿</div>
      <div class="header">
        <div class="header-icon">✏️</div>
        <div>
          <h1>Edit Student</h1>
          <p>Update {{ s['name'] }}'s information ✨</p>
        </div>
      </div>
      <div class="nav">
        <a href="/students">🌷 All Students</a>
      </div>
      <div class="card">
        <h2>🌸 Edit Record — #{{ s['id'] }}</h2>
        <form method="POST">
          <div class="form-group">
            <label>👤 Full Name</label>
            <input type="text" name="name" value="{{ s['name'] }}" required>
          </div>
          <div class="form-group">
            <label>📊 Grade (0–100)</label>
            <input type="number" name="grade" value="{{ s['grade'] }}" min="0" max="100" required>
          </div>
          <div class="form-group">
            <label>🏫 Section</label>
            <input type="text" name="section" value="{{ s['section'] }}" required>
          </div>
          <div class="divider"></div>
          <button type="submit" class="btn btn-primary">💾 Update Student</button>
          <a href="/students" class="btn btn-secondary">Cancel</a>
        </form>
      </div>
    </div>
    """
    return render_template_string(html, s=student)


@app.route('/delete_student/<int:id>')
def delete_student(id):
    conn = get_db()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    if not student:
        conn.close()
        return jsonify({'error': 'Student not found'}), 404
    conn.execute('DELETE FROM students WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('list_students'))


# ── JSON API ──────────────────────────────────────────────────────────────────

@app.route('/api/students', methods=['GET'])
def api_get_students():
    conn = get_db()
    rows = conn.execute('SELECT * FROM students').fetchall()
    conn.close()
    return jsonify([student_to_dict(r) for r in rows])

@app.route('/api/student/<int:id>', methods=['GET'])
def api_get_student(id):
    conn = get_db()
    row = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'Student not found'}), 404
    return jsonify(student_to_dict(row))

@app.route('/api/summary', methods=['GET'])
def api_summary():
    conn = get_db()
    rows = conn.execute('SELECT grade FROM students').fetchall()
    conn.close()
    if not rows:
        return jsonify({'message': 'No students in the database'})
    grades  = [r['grade'] for r in rows]
    passed  = sum(1 for g in grades if g >= 75)
    failed  = len(grades) - passed
    average = round(sum(grades) / len(grades), 2)
    return jsonify({'total': len(grades), 'passed': passed, 'failed': failed, 'average': average})


if __name__ == '__main__':
    app.run(debug=True)
