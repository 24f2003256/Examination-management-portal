# From stackoverflow, #SOreadytohelp! Milky Way!     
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

    student = db.relationship('Students', cascade='all, delete', backref='user', uselist=False, lazy=True)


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
    date = db.Column (db.Date) 

    examiners=db.relationship ('Examiners',cascade = 'all, delete', backref = 'examination', lazy=True)

    rubrics=db.relationship('RubricCriteria', cascade = 'all, delete', backref = 'examination', lazy=True)

    examination_slots = db.relationship ('SlotCreationPeriods', cascade='all, delete', backref='examination', lazy=True)    

    students = db.relationship ('Students', cascade = 'all, delete', backref='examinations', lazy=True) 

class Slot(db.Model): # Parent
    __tablename__ = 'examination_slots'

    slot_id = db.Column(db.Integer, primary_key=True) 
    examination_id = db.Column(db.Integer, db.ForeignKey('examinations.examination_id'), nullable=False) 
    student_id = db.Column (db.Integer, db.ForeignKey ('students.student_id'))  
    examiner_id = db.Column (db.Integer, db.ForeignKey('examiners.examiner_id'), nullable=True) 
    booking_date = db.Column(db.Date, nullable=False) 
    period_id = db.Column (db.Integer, db.ForeignKey('SlotsCreationPeriods.period_id'), primary_key=False)           
    start_time = db.Column(db.Time, nullable=False)     
    end_time = db.Column(db.Time, nullable=False)   
    max_capacity = db.Column(db.Integer, nullable=False, default=30)        
    booked_count = db.Column(db.Integer, nullable=False, default=0)     
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String, nullable=False) 
    created_by = db.Column(db.String)

    @property
    def is_available(self):
        return self.booked_count < self.max_capacity        

    def __repr__(self):
        return f'<ExamSlot {Examination.examination_name} on {self.booking_date} ({self.start_time}-{self.end_time})>' 

    booked_slots = db.relationship ('BookedSlots', cascade = "all, delete", backref = "slots", lazy = True)  

# class Examiner_slot(db.Model):
#     __tablename__

class RubricCriteria (db.Model):
    __tablename__ = 'rubrics_criteria'      

    rubric_id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey('examinations.examination_id'), nullable=False) 
    admin_id = db.Column(db.Integer, db.ForeignKey (User.user_id), nullable = True) 
    criteria_name = db.Column (db.String, nullable = True) 
    # description=db.Column (db.String, nullable = False) 
    

    bookedslots = db.relationship ('BookedSlots', cascade = 'all, delete', backref = 'rubrics', lazy = True)
    admins = db.relationship ('User', cascade = 'all, delete', backref = 'rubrics', lazy = True)    
    criteria = db.relationship ('Criteria', cascade='all, delete', backref = 'rubrics', lazy=True)          

class Criteria (db.Model):
    __tablename__='criteria'

    criteria_id = db.Column(db.Integer, primary_key=True)
    rubric_id=db.Column(db.Integer,db.ForeignKey ('rubrics_criteria.rubric_id'))
    criteria_name = db.Column(db.String)
    description=db.Column (db.String, nullable = False)     

    weightage=db.Column (db.Integer, default=100) 
    max_marks=db.Column (db.Integer) 
    marks_given=db.Column (db.Integer, default=0)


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
    status = db.Column(db.String, nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey('instructors.instructor_id'), nullable=False)
    date_started = db.Column(db.Date)

    instructors = db.relationship('Instructors', cascade='all, delete', backref='course', lazy=True)
    # uselist=False makes course.examination return a single Examination object instead of a list
    examination = db.relationship('Examination', cascade='all, delete', backref='courses', uselist=False, lazy=True) 

    slot_creation_periods = db.relationship('SlotCreationPeriods', cascade='all, delete', backref='courses', lazy=True)  
 
class BookedSlots (db.Model): 
    __tablename__= 'booked_slots'       # slots.rubrics = r, basically, in changeRubrics (user_id) 
    
    booking_id=db.Column (db.Integer, primary_key = True) 
    student_id=db.Column (db.Integer, db.ForeignKey('students.student_id'), primary_key=False)
    status=db.Column(db.String) 
    booking_date=db.Column(db.Date, primary_key=False) 
    rubric_id=db.Column(db.Integer, db.ForeignKey("RubricCriteria.rubric_id"), nullable=False) 
    slot_id=db.Column(db.Integer, db.ForeignKey ('examination_slots.slot_id'), nullable=False) 

   


class Examiners(db.Model):
    __tablename__ = 'examiners'

    examiner_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey('examinations.examination_id'), primary_key=True)
    dept = db.Column(db.String, nullable=False)
    status = db.Column(db.String)
    contact_details = db.Column(db.String)
      
    

class ResultDetails (db.Model):
    __tablename__='result_details'

    result_details_id=db.Column (db.Integer, primary_key = True)  
    result_id=db.Column (db.Integer)
    rubric_id=db.Column (db.Integer) 
    marks_awarded = db.Column (db.Integer) 

class SlotCreationPeriods (db.Model): # Parent
    __tablename__ = 'SlotsCreationPeriods'

    examination_id = db.Column (db.Integer, db.ForeignKey ('examinations.examination_id'))          
    period_id=db.Column (db.Integer, primary_key = True)  
    start_date = db.Column(db.Date, nullable=False) 
    end_date = db.Column(db.Date, nullable=False)   
    status=db.Column(db.String)
    max_capacity = db.Column(db.Integer, nullable=False, default=30)  
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc)) 
    course_name = db.Column (db.String, db.ForeignKey ('courses.course_name'))
                                       
    slots = db.relationship(
    "Slot",
    cascade="all, delete-orphan",
    backref="SlotsCreationPeriods",
    lazy=True
    )

class Students (db.Model): # Parent 
    __tablename__='students'

    student_id=db.Column (db.Integer, db.ForeignKey('users.user_id'), primary_key=True)     
    examination_id = db.Column (db.Integer, db.ForeignKey('examinations.examination_id'))   
    department=db.Column (db.Integer, db.ForeignKey('depts.department_id')) 
    year_no=db.Column (db.String) 
    booked_slots=db.relationship('BookedSlots', cascade='all, delete', backref='students', lazy=True) 
    slots = db.relationship ('Slots', cascade = 'all, delete', backref = 'students', lazy=True)     

class Instructors(db.Model): 
    __tablename__='instructors' 

    instructor_id =   db.Column(db.Integer, primary_key=True) 
    instr_name=db.Column(db.String) # 
    dept= db.Column(db.String, db.ForeignKey ('depts.department_id'), nullable=False) # 
    course_id=db.Column (db.String, db.ForeignKey('courses.course_id'), nullable=False) 
    
    courses=db.relationship('Course', cascade='all, delete', backref='instructor', lazy=True) 


class Departments (db.Model):
    __tablename__='depts'

    department_id=db.Column(db.Integer, primary_key=True, unique=True)      
    department_name=db.Column(db.String, unique = True)     
    instructors=db.relationship('Instructors', cascade='all,delete',backref='departments',lazy=True)  

    students = db.relationship('Students', cascade = 'all, delete', backref = 'departments', lazy=True)         
    






    



