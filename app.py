from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'docpat_hackathon_secret' 

# --- DATABASE CONFIGURATION ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///docpat.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- DATABASE MODELS ---
class Hospital(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    assigned_doctor = db.Column(db.String(100), default="Unassigned") 

class HospitalRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_email = db.Column(db.String(100), nullable=False)
    hospital_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default="Pending")

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    hospital_name = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default="Pending")

class ScanReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    hospital_name = db.Column(db.String(100), nullable=False)
    scan_type = db.Column(db.String(100), nullable=False)
    details = db.Column(db.String(500), nullable=False)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class MedicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    diagnosis = db.Column(db.String(200), nullable=False)
    notes = db.Column(db.String(500), nullable=False)

with app.app_context():
    db.create_all()

# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/<role>')
def login_pages(role):
    if role.lower() in ['superadmin', 'hospital', 'doctor', 'patient']:
        return render_template('login.html', role=role.capitalize())
    return redirect('/')

# --- DASHBOARD VIEWS ---
@app.route('/superadmin_dashboard_view')
def superadmin_dashboard_view():
    return render_template('superadmin_dashboard.html', hospitals=Hospital.query.all())

@app.route('/patient_dashboard_view')
def patient_dashboard_view():
    hospitals = Hospital.query.all()
    reports = ScanReport.query.all()
    # Find which hospitals this patient is already linked to
    my_links = HospitalRequest.query.filter_by(status="Accepted").all()
    return render_template('patient_dashboard.html', hospitals=hospitals, reports=reports, my_links=my_links)

@app.route('/hospital_dashboard_view')
def hospital_dashboard_view():
    pending_reqs = HospitalRequest.query.filter_by(status="Pending").all()
    accepted_patients = HospitalRequest.query.filter_by(status="Accepted").all()
    doctors = Doctor.query.all()
    appointments = Appointment.query.all()
    return render_template('hospital_dashboard.html', pending=pending_reqs, patients=accepted_patients, doctors=doctors, appointments=appointments)

@app.route('/doctor_dashboard_view')
def doctor_dashboard_view():
    return render_template('doctor_dashboard.html', records=MedicalRecord.query.all())

# --- ACTION HANDLERS ---
@app.route('/login_submit', methods=['POST'])
def login_submit():
    role, email, password = request.form.get('role'), request.form.get('email'), request.form.get('password')
    if role == 'Superadmin' and email == 'cheguevera624@gmail.com' and password == '1234':
        return redirect(url_for('superadmin_dashboard_view'))
    if role == 'Patient': return redirect(url_for('patient_dashboard_view'))
    if role == 'Hospital': return redirect(url_for('hospital_dashboard_view'))
    if role == 'Doctor': return redirect(url_for('doctor_dashboard_view'))
    return redirect('/')

@app.route('/register_submit', methods=['POST'])
def register_submit():
    db.session.add(Patient(name=request.form.get('name'), email=request.form.get('email'), password=request.form.get('password')))
    db.session.commit()
    return redirect(url_for('login_pages', role='patient'))

@app.route('/add_hospital_submit', methods=['POST'])
def add_hospital_submit():
    db.session.add(Hospital(name=request.form.get('hospital_name'), email=request.form.get('email'), password=request.form.get('password')))
    db.session.commit()
    return redirect(url_for('superadmin_dashboard_view'))

@app.route('/send_hospital_request', methods=['POST'])
def send_hospital_request():
    db.session.add(HospitalRequest(patient_name=request.form.get('patient_name'), patient_email=request.form.get('patient_email'), hospital_name=request.form.get('hospital_name')))
    db.session.commit()
    return redirect(url_for('patient_dashboard_view'))

@app.route('/accept_patient/<int:id>')
def accept_patient(id):
    req = db.session.get(HospitalRequest, id)
    if req: req.status = "Accepted"
    db.session.commit()
    return redirect(url_for('hospital_dashboard_view'))

@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    db.session.add(Appointment(patient_name=request.form.get('patient_name'), hospital_name=request.form.get('hospital_name'), date=request.form.get('date')))
    db.session.commit()
    return redirect(url_for('patient_dashboard_view'))

@app.route('/approve_appointment/<int:id>')
def approve_appointment(id):
    appt = db.session.get(Appointment, id)
    if appt: appt.status = "Approved ✅"
    db.session.commit()
    return redirect(url_for('hospital_dashboard_view'))

@app.route('/add_report', methods=['POST'])
def add_report():
    db.session.add(ScanReport(patient_name=request.form.get('patient_name'), hospital_name=request.form.get('hospital_name'), scan_type=request.form.get('scan_type'), details=request.form.get('details')))
    db.session.commit()
    return redirect(url_for('hospital_dashboard_view'))

@app.route('/add_doctor_submit', methods=['POST'])
def add_doctor_submit():
    db.session.add(Doctor(name=request.form.get('doc_name'), specialty=request.form.get('specialty'), email=request.form.get('email'), password=request.form.get('password')))
    db.session.commit()
    return redirect(url_for('hospital_dashboard_view'))

@app.route('/manage_patient_submit', methods=['POST'])
def manage_patient_submit():
    db.session.add(MedicalRecord(patient_name=request.form.get('patient_name'), diagnosis=request.form.get('diagnosis'), notes=request.form.get('notes')))
    db.session.commit()
    return redirect(url_for('doctor_dashboard_view'))

if __name__ == '__main__':
    app.run(debug=True)