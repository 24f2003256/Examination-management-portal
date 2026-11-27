# From stackoverflow question, #SOreadytohelp 
from flask_sqlalchemy import SQLAlchemy  
from datetime import datetime, timezone

db=SQLAlchemy()

class User(db.Model): # Parent
    __tablename__='users'
    user_id=db.Column(db.Integer,primary_key=True)
    mail_id=db.Column(db.String(100),unique=True,nullable=False)
    password=db.Column(db.String(100),nullable=False)
    user_name=db.Column(db.String,nullable=False) 
    role=db.Column(db.Integer,default=2)  
    is_approved=db.Column (db.Boolean, default = True)  
    profiles = db.relationship ('Profile', cascade='all,delete', backref='user', lazy=True)  
    examiners = db.relationship ('Examiners', cascade='all,delete', backref='user', lazy=True) 

    def __repr__(self):
        return "<User's name is %r>" % self.user_name

class Profile (db.Model): 
    __tablename__='profiles'
    profile_id=db.Column(db.Integer,primary_key=True)  
    user_id=db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    full_name=db.Column(db.String,nullable=False)  
    address=db.Column(db.String,nullable=True)  
    phone_no=db.Column(db.String,nullable=False)  

class Examination(db.Model):
    __tablename__='examinations'

    examination_id=db.Column (db.Integer, primary_key = True) 
    course_id=db.Column(db.Integer, db.ForeignKey ('courses.course_id'), nullable=False)
    examination_name=db.Column (db.String, nullable=True) 
    type=db.Column (db.String, nullable=True) 
    max_marks=db.Column (db.String, nullable=False)
    duration=db.Column (db.String, nullable=False) 

    rubrics=db.relationship('RubricCriteria', cascade = 'all, delete', backref = 'examination', lazy=True)

class Slot(db.Model): # Parent
    __tablename__ = 'examination_slots'

    slot_id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, nullable=False)
    examiner_id = db.Column (db.Integer, nullable=False) 
    date = db.Column(db.Date, nullable=False)
    period_id = db.Column (db.Integer, db.ForeignKey('slot_creation_periods.period_id'), primary_key=False)        
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    max_capacity = db.Column(db.Integer, nullable=False, default=30)    
    booked_count = db.Column(db.Integer, nullable=False, default=0)     
    lecture_hall_id = db.Column(db.Integer, db.ForeignKey('lecture_halls.lecture_halls_id'), nullable=False)  
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.Integer) 

    @property
    def is_available(self):
        return self.booked_count < self.max_capacity

    def __repr__(self):
        return f'<ExamSlot {Examination.examination_name} on {self.date} ({self.start_time}-{self.end_time})>' 

    booked_slots = db.relationship ('BookedSlots', cascade = "all, delete", backref = "slots", lazy = True)  
    
class RubricCriteria (db.Model):
    __tablename__ = 'rubrics_criteria'

    rubric_id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey(Examination.examination_id), nullable=False)
    admin_id = db.Column(db.Integer, db.ForeignKey (User.user_id), nullable = False) 
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    rubric_name = db.Column (db.String, nullable = False) 
    description=db.Column (db.String, nullable = False) 
    updated_at = db.Column(db.DateTime) 
    status = db.Column(db.Integer)  
    max_marks=db.Column (db.Integer) 
    is_calc_allowed=db.Column (db.Boolean) 

    admins = db.relationship ('User', cascade = 'all, delete', backref = 'rubrics', lazy = True) 

class Results (db.Model):
    __tablename__='results' 

    results_id=db.Column (db.Integer, primary_key=True) 
    booking_id=db.Column (db.Integer, db.ForeignKey('booked_slots.booking_id'), nullable=False)
    marks=db.Column (db.Integer)

class Course(db.Model):
    __tablename__ = 'courses'

    course_id = db.Column(db.Integer, primary_key=True)
    course_name = db.Column(db.String, nullable=False)
    course_code = db.Column(db.String, nullable=False)
    description = db.Column(db.String, nullable=False)
    status = db.Column(db.Integer, nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey('instructors.instructor_id'), nullable=False)
    date_started = db.Column(db.Date)

    instructors = db.relationship('Instructors', cascade='all, delete', backref='course', lazy=True)
    # uselist=False makes course.examination return a single Examination object instead of a list
    examination = db.relationship('Examination', cascade='all, delete', backref='courses', uselist=False, lazy=True)   
 
class BookedSlots (db.Model): 
    __tablename__= 'booked_slots'
    
    booking_id=db.Column (db.Integer, primary_key = True) 
    student_id=db.Column (db.Integer, db.ForeignKey('students.student_id'), primary_key=False)
    status=db.Column(db.Integer)
    booking_date=db.Column(db.Date, primary_key=False) 
    slot_id=db.Column(db.Integer, db.ForeignKey ('examination_slots.slot_id'), nullable=False) 



class LectureHalls (db.Model):
    __tablename__ = 'lecture_halls'

    lecture_halls_id = db.Column (db.Integer, primary_key = True) 
    name = db.Column(db.String)
    buliding_name = db.Column(db.String)
    hall_capacity = db.Column(db.Integer)
    slots = db.relationship('Slot', cascade='all,delete', backref='lecture_halls', lazy=True) 

class Examiners (db.Model):
    __tablename__ = 'examiners'

    examiner_id = db.Column (db.Integer, db.ForeignKey (User.user_id), primary_key = True )  
    dept = db.Column(db.String,nullable=False)  
    status = db.Column(db.Integer)
    instructor_examiners = db.relationship('Instructor_Examiners', cascade='all, delete', backref='examiners', lazy=True)

class ResultDetails (db.Model):
    __tablename__='result_details'

    result_details_id=db.Column (db.Integer, primary_key = True)  
    result_id=db.Column (db.Integer)
    rubric_id=db.Column (db.Integer) 
    marks_awarded = db.Column (db.Integer) 

class SlotCreationPeriods (db.Model): # Parent
    __tablename__ = 'slot_creation_periods'

    period_id=db.Column (db.Integer, primary_key = True)  
    start_date=db.Column(db.Date)
    end_date=db.Column(db.Date)
    status=db.Column(db.Integer)
    created_by=db.Column(db.String)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc)) 

class Students (db.Model): # Parent 
    __tablename__='students'

    student_id=db.Column (db.Integer, primary_key=True)
    department=db.Column (db.String) 
    year_no=db.Column (db.String) 
    booked_slots=db.relationship('BookedSlots', cascade='all, delete', backref='students', lazy=True) 

class AdminRubrics(db.Model):
    __tablename__='admin_rubrics'
    
    admin_id=db.Column(db.Integer, primary_key=True)
    rubrics_id=db.Column(db.Integer)

class Instructors(db.Model): 
    __tablename__='instructors' 

    instructor_id =   db.Column(db.Integer, primary_key=True) 
    instr_name=db.Column(db.String) # 
    dept= db.Column(db.String, db.ForeignKey ('depts.department_id'), nullable=False) # 
    course_id=db.Column (db.String, db.ForeignKey('courses.course_id'), nullable=False) 
    instructor_examiners=db.relationship('Instructor_Examiner', cascade='all, delete', backref='instructor_id', lazy=True) 
    courses=db.relationship('Course', cascade='all, delete', backref='instructor', lazy=True) 

class InstructorExaminer (db.Model):
    __tablename__='instructor_examiner'

    instructor_id=   db.Column(db.Integer, db.ForeignKey('instructors.instructor_id'), primary_key=True)
    examiner_id=db.Column (db.Integer, db.ForeignKey('examiners.examiner_id'), primary_key = True)   

class Departments (db.Model):
    __tablename__='depts'

    department_id=db.Column(db.Integer, primary_key=True)    
    department_name=db.Column(db.String)
    instructors=db.relationship('Instructors', cascade='all,delete',backref='departments',lazy=True)  









    
