import os
from collections import defaultdict
from datetime import datetime
import atexit

# ---------------------------------------------
# FLASK APP & FIREBASE CONFIGURATION
# ---------------------------------------------
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import firebase_admin
from firebase_admin import credentials, db

app = Flask(__name__)
app.secret_key = os.urandom(24)

# --- Firebase Configuration ---
cred = credentials.Certificate("college-project-4e69b-firebase-adminsdk-fbsvc-45dbe17a77.json")
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://college-project-4e69b-default-rtdb.asia-southeast1.firebasedatabase.app/'
})

def get_db_ref():
    """Returns a reference to the root of the Firebase Realtime Database."""
    return db.reference('/')

# ----------------------------
# HELPER FUNCTIONS
# ----------------------------
def get_year_specific_position(year):
    """Returns the voting position based on the student's year."""
    if year == 1:
        return 'I DC REPRESENTATIVE'
    elif year == 2:
        return 'II DC REPRESENTATIVE'
    elif year == 3:
        return 'III DC REPRESENTATIVE'
    elif year == 4:
        return 'PG REPRESENTATIVE'
    return None

# ----------------------------
# VOTE LOGGING SYSTEM
# ----------------------------
vote_log_file = "votes_log.txt"
vote_counter = defaultdict(int)

def log_vote(chairman_id, rep_id):
    """Logs each vote into txt file and updates counter"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] Chairman: {chairman_id}, Representative: {rep_id}\n"
    
    # Append to file
    with open(vote_log_file, "a") as f:
        f.write(log_entry)
    
    # Update in-memory counter
    vote_counter[chairman_id] += 1
    vote_counter[rep_id] += 1

def print_final_results():
    """Prints final tally when server stops"""
    print("\n========== FINAL VOTE RESULTS ==========")
    if not vote_counter:
        print("⚠ No votes were cast.")
    else:
        for candidate_id, count in vote_counter.items():
            print(f"Candidate {candidate_id}: {count} votes")
    print("========================================\n")

# Register shutdown hook
atexit.register(print_final_results)

# ----------------------------
# STUDENT AUTH & VOTING ROUTES
# ----------------------------
@app.route('/')
def index():
    if 'roll_number' in session:
        return redirect(url_for('vote'))
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    roll_number = request.form.get('roll_number', '').strip().upper()
    admission_number = request.form.get('admission_number', '').strip()

    if not roll_number or not admission_number:
        flash("Both Roll Number and Admission Number are required.", "error")
        return redirect(url_for('index'))

    ref = get_db_ref()
    students_ref = ref.child('students')
    student = students_ref.child(roll_number).get()

    if student and student['admission_number'] == admission_number:
        if student['has_voted']:
            flash("This roll number has already voted.", "error")
            return redirect(url_for('index'))
        else:
            session['roll_number'] = student['roll_number']
            return redirect(url_for('vote'))
    else:
        flash("Invalid credentials. Please check your Roll Number and Admission Number.", "error")
        return redirect(url_for('index'))

@app.route('/scan', methods=['POST'])
def scan():
    data = request.get_json()
    roll_number = data.get('roll_number', '').strip().upper()

    if not roll_number:
        return jsonify({'success': False, 'message': 'No roll number received.'})

    ref = get_db_ref()
    students_ref = ref.child('students')
    student = students_ref.child(roll_number).get()

    if student:
        if student['has_voted']:
            return jsonify({'success': False, 'message': 'This roll number has already voted.'})
        else:
            session['qr_roll_number'] = student['roll_number']
            return jsonify({'success': True, 'prefill': True, 'roll_number': student['roll_number']})
    else:
        return jsonify({'success': False, 'message': 'Invalid roll number.'})

@app.route('/vote', methods=['GET', 'POST'])
def vote():
    if 'roll_number' not in session:
        return redirect(url_for('index'))

    roll_number = session['roll_number']
    ref = get_db_ref()
    students_ref = ref.child('students')
    student = students_ref.child(roll_number).get()

    if not student or student['has_voted']:
        session.pop('roll_number', None)
        flash("You have already voted or are not eligible.", "info")
        return redirect(url_for('index'))

    if request.method == 'POST':
        chairman_id = request.form.get('chairman')
        rep_id = request.form.get('representative')

        if not chairman_id or not rep_id:
            flash("You must make a selection for both positions.", "error")
            return redirect(url_for('vote'))
        else:
            try:
                # Save vote in Firebase
                votes_ref = ref.child('votes').child(roll_number)
                votes_ref.set({
                    'candidate_id_chairman': chairman_id,
                    'candidate_id_rep': rep_id
                })

                # Mark student as voted
                students_ref.child(roll_number).update({'has_voted': True})

                # NEW: Log the vote
                log_vote(chairman_id, rep_id)

                session.pop('roll_number', None)
                return redirect(url_for('thank_you'))
            except Exception as e:
                return render_template('error.html', message=f"An error occurred: {e}")

    candidates_ref = ref.child('candidates')
    candidates_data = candidates_ref.get()

    year_specific_position = get_year_specific_position(student['year'])
    chairman_candidates = []
    representative_candidates = []

    if candidates_data:
        for key, candidate in candidates_data.items():
            candidate['id'] = key
            if candidate['position'] == 'THE CHAIRMAN':
                chairman_candidates.append(candidate)
            elif candidate['position'] == year_specific_position:
                representative_candidates.append(candidate)

    # Sort with NOTA last
    chairman_candidates.sort(key=lambda x: (x['name'] == 'NOTA', x['name']))
    representative_candidates.sort(key=lambda x: (x['name'] == 'NOTA', x['name']))

    return render_template(
        'vote.html',
        student=student,
        chairman_candidates=chairman_candidates,
        rep_candidates=representative_candidates,
        rep_position_name=year_specific_position
    )

@app.route('/thank_you')
def thank_you():
    return render_template('thank_you.html', message="Thank you for casting your vote!")

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ----------------------------
# ADMIN ROUTES
# ----------------------------
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if 'admin_user' in session:
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        ref = get_db_ref()
        admins_ref = ref.child('admins')
        admin = admins_ref.child(username).get()

        if admin and admin['password'] == password:
            session['admin_user'] = admin['username']
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials.", "error")

    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_user' not in session:
        return redirect(url_for('admin_login'))

    ref = get_db_ref()
    students_ref = ref.child('students')
    votes_ref = ref.child('votes')
    candidates_ref = ref.child('candidates')

    students = students_ref.get() or {}
    all_students_list = []
    for roll_number, s_data in students.items():
        s_data['roll_number'] = roll_number
        all_students_list.append(s_data)
    all_students_list.sort(key=lambda s: s['name'])
    
    voted_students = [{'name': s['name'], 'roll_number': s['roll_number']} for s in students.values() if s.get('has_voted')]
    voted_students.sort(key=lambda s: s['name'])

    votes = votes_ref.get() or {}
    candidates = candidates_ref.get() or {}

    vote_counts = defaultdict(int)
    for vote in votes.values():
        vote_counts[vote['candidate_id_chairman']] += 1
        vote_counts[vote['candidate_id_rep']] += 1

    results = defaultdict(list)
    for cand_id, cand_data in candidates.items():
        cand_data['id'] = cand_id
        cand_data['vote_count'] = vote_counts.get(cand_id, 0)
        results[cand_data['position']].append(cand_data)

    for position in results:
        results[position].sort(key=lambda x: x['vote_count'], reverse=True)

    draw_status = {}
    for position, candidates_list in results.items():
        if len(candidates_list) > 1 and candidates_list[0]['vote_count'] > 0 and candidates_list[0]['vote_count'] == candidates_list[1]['vote_count']:
            draw_status[position] = True
        else:
            draw_status[position] = False

    positions = sorted(list(set(c['position'] for c in candidates.values())))

    all_candidates = []
    for cand_id, cand_data in candidates.items():
        if cand_data['name'] != 'NOTA':
            cand_data['id'] = cand_id
            all_candidates.append(cand_data)
    all_candidates.sort(key=lambda c: (c['position'], c['name']))

    return render_template('admin_dashboard.html',
                           voted_students=voted_students,
                           all_students=all_students_list,
                           results=results,
                           all_candidates=all_candidates,
                           positions=positions,
                           draw_status=draw_status)

@app.route('/admin/add_candidate', methods=['POST'])
def add_candidate():
    if 'admin_user' not in session:
        return redirect(url_for('admin_login'))

    name = request.form.get('name')
    position = request.form.get('position')

    if not name or not position:
        flash("Candidate name and position are required.", "error")
        return redirect(url_for('admin_dashboard'))

    ref = get_db_ref()
    candidates_ref = ref.child('candidates')

    try:
        candidates_ref.push({
            'name': name,
            'position': position
        })
        flash(f"Candidate '{name}' added successfully for position '{position}'.", "success")
    except Exception as e:
        flash(f"Error adding candidate: {e}", "error")

    return redirect(url_for('admin_dashboard'))

@app.route('/admin/remove_candidate/<string:candidate_id>', methods=['POST'])
def remove_candidate(candidate_id):
    if 'admin_user' not in session:
        return redirect(url_for('admin_login'))

    ref = get_db_ref()
    candidates_ref = ref.child('candidates')

    try:
        candidate_to_remove = candidates_ref.child(candidate_id).get()
        if candidate_to_remove and candidate_to_remove['name'] != 'NOTA':
            candidates_ref.child(candidate_id).delete()
            flash("Candidate removed successfully.", "success")
        else:
            flash("Candidate not found or cannot be removed (NOTA is protected).", "warning")
    except Exception as e:
        flash(f"Error removing candidate: {e}.", "error")

    return redirect(url_for('admin_dashboard'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_user', None)
    return redirect(url_for('index'))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html', message="Page not found."), 404

if __name__ == '__main__':
    app.run(debug=True, port=5001)