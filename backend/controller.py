import requests
from datetime import date, timedelta, time

from flask import render_template,request,redirect,url_for, flash   
from flask import current_app as app
from backend.models import *    
from sqlalchemy import String, Text, Unicode, UnicodeText, or_, select 


@app.route("/")
def home():
    return render_template("index.html")    


@app.route("/login", methods=["GET", "POST"])                                                                                                                                                                                                               
def user_login():

    if request.method == "POST":

        mailid = request.form.get("username")
        pwd = request.form.get("password")

        #print("Email/Username:", mailid)
        #print("Password received:", bool(pwd))
        user=User.query.filter_by(mail_id=mailid,password=pwd).first()
        if user and user.role==2:
            return redirect(url_for('examiner_dashboard',user_id=user.user_id))  
        elif user and user.role==1:
            return redirect(url_for('admin_dashboard', user_id=user.user_id))    
        elif user and user.role==3:
            return redirect(url_for("studentDashboard", user_id=user.user_id))   

    return render_template("login.html",err_msg='Incorrect credentials')

@app.route("/signup", mtehods=["GET","POST"])
def signup ():
    if request.method == "POST":
        un=request.form.get("un")
        pw=request.form.get("pw")
        fn=request.form.get("fn")
        usr_type=request.form.getlist("type")
        ph=request.form.get("ph")
        dept=request.form.get("dept")

        if usr_type[0]=="Examiner":
            user=User(mail_id=un, password=pw,user_name=fn,role=2)
        else:
            user=User(mail_id=un, password=pw,user_name=fn,role=3)

        db.session.add(user)
        db.session.commit()

        return redirect(url_for("user_login"))

    return render_template ("signup.html")      


@app.route("/admin/<int:user_id>/",methods=["GET","POST"])
def admin_dashboard(user_id): # fine
    user=User.query.get_or_404(user_id) 
    courses=Course.query.all()
    depts=Departments.query.all()
    instructors=Instructors.query.all()
    return render_template("admin_dashboard.html",user=user,courses=courses, depts=depts, instructors=instructors) 

@app.route ("/admin/courses/<int:user_id>/", methods=["GET"])
def viewCourses (user_id): # fine
    courses = db.session.execute(db.select(Course)).scalars().all()
    return render_template("admin_courses.html", courses=courses)  

@app.route ("/admin/courses/<int:course_id>/update", methods=["GET","POST"]) 
def editCourses(course_id): # fine
    course=Course.query.get_or_404(course_id)
    if request.method == "POST":
          
          new_cc=request.form.get("course_code") 
          new_name=request.form.get("course_name") 
          new_description = request.form.get("description")
          new_status = request.form.getlist("status")
          new_date_started = request.form.get("date")
          new_instructor=request.form.get("instructor")
          
          db.session.commit()
    
    return render_template("admin_courses.html")       

@app.route ("/admin/courses/add/<int:user_id>", methods=["GET","POST"]) 
def addCourses (user_id):               # fine
    user=User.query.get_or_404(user_id)

    if request.method=='POST':

        new_instructor = Instructors (instr_name = request.form.get ("instr_name"))         
        new_course = Course (course_code=request.form.get('course_code'), course_name=request.form.get('course_name'), description=request.form.get ('description'), status=request.form.getlist('status'), date_started=request.form.get ('date_started'), instructor = new_instructor)
        db.session.add(new_course) 
        db.session.commit () 

        new_instructor_course_id = new_course.course_id
        instructor = Instructors.query.get_or_404 (new_course.instructor_id) 

        instructor.course_id=new_instructor_course_id 

        course_name = Instructors.courses.course_name 
        if course_name=="Physics - 1": 
            instructor.dept="Physics"  
        elif course_name=="Maths - 1":
            instructor.dept="Maths"      

        db.session.commit () 

        return redirect (url_for ("viewCourses"), user_id=user.user_id) 

    else:
        return render_template ("admin_courses.html", user_id=user_id) # ?? 







@app.route ("/admin/courses/<int: user_id>/<int:course_id>/delete", methods=["GET", "POST"])
def deleteCourses (user_id, course_id):         # fine
    user = User.query.get_or_404(user_id) 
    course = Course.query.get_or_404 (course_id) 

    db.session.delete (course) 
    db.session.commit() 
    return redirect(url_for("viewCourses", user_id=user.id))    


    



@app.route ( "/admin/examiners/<int: user_id>/" )
def viewExaminers(user_id): # fine      

    user=User.query.get_or_404(user_id) 
      
    examiners = Examiners.query.all() 

    return render_template ("admin_examiners.html", user=user, examiners=examiners)   

@app.route(
    "/admin/examiners/<int:user_id>/slots/<int:slot_id>/approve",
    methods=["GET", "POST"]
)
def approveExaminerSlot(user_id, slot_id):  # fine 🟩 

    user = User.query.get_or_404(user_id)

    if user.role != 1:
        flash("Unauthorized access!", "error")
        return redirect(url_for("home"))

    slot = Slot.query.filter_by(
        slot_id=slot_id,
        created_by="Examiners",
        period_id=None if False else Slot.period_id
    ).first_or_404()

    if slot.period_id is None:
        flash("This slot is not subject to examiner slot approval.", "error")
        return redirect(url_for("viewExaminations"))

    if request.method == "POST":

        decision = request.form.get("decision")

        if decision == "Approve":
            slot.status = "Available"
            flash("Examiner slot approved successfully!", "success")

        elif decision == "Disapprove":
            slot.status = "Rejected"
            flash("Examiner slot disapproved.", "success")

        else:
            flash("Invalid decision.", "error")
            return redirect(request.url)

        db.session.commit()

        return redirect(url_for("viewExaminations"))

    return render_template(
        "approve_examiner_slot.html",
        user=user,
        slot=slot
    )    

@app.route ("/admin/examinations/")
def viewExaminations ():
    
	examinations = Examination.query.all () 

	return render_template ( "admin_examinations.html", examinations=examinations)


@app.route("/admin/examinations/addexams")
def addExaminations ():
    if request.method == "POST":
        new_exam = Examination (examination_name=request.form.get('examination_name'), max_marks=request.form.get('max_marks'), course_code=request.form.get('course_code'), course_name=Course(course_name=request.form.get('course_name')), type=request.form.get('type'), duration=request.form.get('duration'), date=request.form.get('date'))
        db.session.add(new_exam) 
        db.session.commit () 

        return redirect (url_for ("viewExaminations"))  

    return render_template ("addexaminations.html"      )



@app.route ("/admin/examinations/<int: user_id>/delete/<int: examination_id>")  
def deleteExaminations (user_id, examination_id):
    exam = db.get_or_404(Examination, examination_id)

    db.session.delete(exam)
    db.session.commit()

    return redirect (url_for("viewExaminations"))   

@app.route ("/admin/examination/<int: user_id>/edit/<int: examination_id>", methods=["GET", "POST"]) 
def editExaminations (user_id, examination_id):              
    exam = db.get_or_404(Examination, examination_id)

    if request.method == "POST": 

        new_code = request.form.get("course_code")
        exam.courses.course_code = new_code
        exam.examination_name = request.form.get("examination_name")  
        exam.max_marks=request.form.get ("max_marks")
        exam.duration=request.form.get ("duration")  
        exam.type=request.form.get ("type")  
        exam.date=request.form.get ("date")     
        exam.courses.course_name = request.form.get("course_name")

        db.session.commit()
        return redirect (url_for("viewExaminations"))
    
    return render_template ("edit_examinations.html", exam=exam) 

@app.route ("/admin/examination/<int:user_id>/addrubrics/<int:examination_id>", methods = ["GET","POST"])
def addrubricsadmin(user_id,exam_id):
    user = User.query.get_or_404(user_id)
    exam = Examination.query.get(exam_id)

    if request.method=="POST":
        rubricCriteria = RubricCriteria(examination_id=exam_id,admin_id=user_id,criteria_name = request.form.get("name"))           

        db.session.add(rubricCriteria)
        db.session.commit()

        new_criteria = [
            Criteria (rubric_id = rubricCriteria.rubric_id, criteria_name=request.form.get ("c_name_1"), max_marks=35, weightage=35,description=request.form.get ("c_desc_1")),
            Criteria (rubric_id = rubricCriteria.rubric_id, criteria_name=request.form.get ("c_name_2"), max_marks=35, weightage=35,description=request.form.get ("c_desc_2")),
            Criteria(rubric_id = rubricCriteria.rubric_id,criteria_name=request.form.get ("c_name_1"), max_marks=30, weightage=30,description=request.form.get ("c_desc_3"))
        ]                       

        db.session.add_all(new_criteria)
        db.session.commit () 

        return redirect (url_for("viewExaminations"))           

    return render_template ("addrubricsasadmin.html", user=user, exam=exam)     

@app.route ("/admin/examination/<int: user_id>/showslots")
def showSlots (user_id):    
    user=User.query.get_or_404 (user_id)    

    slots = Slot.query.filter_by (created_by = "Examiners").all()   

    return render_template ("showSlots.html", slots = slots, user=user)     

@app.route ("/admin/examiners/<int:user_id>/activateordeactivate")
def activate_deactivate (user_id):
    user=User.query.get_or_404 (user_id)    

    not_deactivated = db.session.query (Examiners, User).outerjoin(User).filter_by (Examiners.status="Not_Deactivated" and User.is_approved=True)

    deactivated = db.session.query (Examiners,User).outerjoin(User).filter_by (Examiners.status="Deactivated" and User.is_approved=False)       

    return render_template ("show_activated_deactivated.html", not_deactivated=not_deactivated, deactivated=deactivated)        



@app.route ("/admin/examination/<int: user_id>/viewrubrics/<int: examination_id>", methods=["GET", "POST"])
def viewRubrics (user_id, examination_id): 
    user = User.query.get_or_404(user_id)
    exam = Examination.query.get(examination_id)
    r_c = RubricCriteria.query.filter_by (examination_id = examination_id).first()

    if r_c:
        criteria = r_c.criteria
        return render_template ("view_rubrics.html", rubrics=r_c, criteria=criteria, user=user, exam=exam)
    else:
        return render_template ("view_rubrics2.html", rubrics=r_c, user=user, exam=exam)          

@app.route("/admin/examination/<int: user_id>/editrubrics/<int: examination_id>", methods=["GET", "POST"]) 
def editRubrics(user_id, examination_id):   
    user=db.get_or_404(User,user_id)            
    exam = Examination.query.get_or_404(examination_id)                 
    rubrics = RubricCriteria.query.filter_by(examination_id=examination_id).first()                     

    if request.method=="POST":
        if rubrics is not None:
            rubrics.criteria_name = request.form.get("name")    

        db.session.commit()

    return render_template("edit_rubrics.html", user=user, rubrics=rubrics) 

@app.route ("/admin/examination/<int: user_id>/createslots/<int:examination_id>", methods=["GET", "POST"])
def createSlotsCreations (user_id, examination_id): 
    user = db.get_or_404(User, user_id)     
    examination = db.get_or_404 (Examination, examination_id) 
    if request.method=="POST": 
        new_exam_id = request.form.get("exam_id")
        new_date = request.form.get("date")
        new_start_time = request.form.get("start_time")
        new_end_time=request.form.get("end_time")
        max_cap=request.form.get ("max_cap")
        status=request.form.get ("status")      

        slotcreationperiod = SlotCreationPeriods (start_time = new_start_time, end_time=new_end_time, status=status, examination_id=examination.examination_id, course_name=examination.courses.course_name, max_capacity=max_cap)           
        db.session.add (slotcreationperiod) 
        db.session.commit ()    

        return render_template ("createslotscreations.html", examination=examination) 

    return redirect(url_for("editExaminations", user_id = user.user_id, examination_id = examination.examination_id))   

    

def escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

@app.route("/search<int: user_id>")
def search(user_id): 
    user = User.query.get_or_404(user_id)       
    query = request.args.get("q", "").strip()
    grouped_results = {}

    if query:
        safe_query = escape_like(query)
        pattern = f"%{safe_query}%"

        db.metadata.reflect(bind=db.engine)

        for table_name, table in db.metadata.tables.items():
            if table_name.startswith("sqlite_"):
                continue

            conditions = []
            for col in table.columns:
                if isinstance(col.type, (String, Text, Unicode, UnicodeText)):
                    conditions.append(col.ilike(pattern, escape="\\"))

            if not conditions:
                continue

            stmt = select(table).where(or_(*conditions)).limit(15)
            rows = db.session.execute(stmt).mappings().all()

            if rows:
                dict_rows = []
                for row in rows:
                    dict_rows.append(dict(row))
                grouped_results[table_name] = dict_rows

    return render_template("search.html", results=grouped_results, query=query)

@app.route ("/examiner/<int:user_id>/")
def examiner_dashboard(user_id):
    user=User.query.get_or_404(user_id)
    courses=Course.query.all()
    instructors=Instructors.query.all()
    depts=Departments.query.all()

    examiner = Examiners.query.get(user_id)
    if (user.is_approved == False and examiner.status=="Deactivated"):
        deactivated(user_id)    
        if (user.is_approved == True and examiner.status=="Approved"):
            activated(user_id)      
    return render_template("examiner_dashboard.html", courses=courses, instructors=instructors, depts=depts, user=user) 

@app.route ("/examiner/<int:user_id>/examinations/")
def examiner_examinations(user_id):

        
    user=User.query.get_or_404(user_id) 

    examiner = Examiners.query.get(user_id)

    if (user.is_approved == False and examiner.status=="Deactivated"):
        deactivated(user_id)        

    target_examiner_id = user.user_id  
    examinations = (
    Examination.query.join(Examiners)
    .filter(Examiners.examiner_id == target_examiner_id)
    .all()
)

    return render_template("examiner_examinations.html", user=user, examinations=examinations) 

@app.route ("/examiner/<int:user_id>/examinations/<int:exam_id>/availability/")
def availablity (user_id,exam_id):
    user = User.query.get_or_404(user_id)
    exam = Examination.query.get_or_404(exam_id)

    examiners = Examiners.query.get_or_404 (tuple([user.user_id, exam.examination_id]), description="Not found examiners!" )    

    if (user.is_approved == False and examiners.status=="Deactivated"):
        deactivated (user_id)           
                
        if (user.is_approved == True and examiners.status == "Approved"):
            activated (user_id)      
    


    av_slots = Slot.query.filter((Slot.period_id==None) & (Slot.created_by=="Admins"))

    return render_template ("availability.html", l1=[exam.examination_id, examiners.examiner_id],av_slots=av_slots)     


@app.route(
    "/examiner/<int: user_id>/examinations/create_slots/<int:exam_id>",
    methods=["GET", "POST"]
)
def create_st_as_examiner(user_id, exam_id):

    user = User.query.get_or_404(user_id)
    exam = Examination.query.get_or_404(exam_id)

    examiner = Examiners.query.filter_by(
        examiner_id=user_id,
        examination_id=exam_id
    ).first_or_404()

    today = date.today()

    active_period = SlotCreationPeriods.query.filter(
        SlotCreationPeriods.examination_id == exam_id,
        SlotCreationPeriods.status == "Open",
        SlotCreationPeriods.start_date <= today,
        SlotCreationPeriods.end_date >= today
    ).first()

    admin_slots = Slot.query.filter_by(
        examination_id=exam_id,
        created_by="Admins",
        status="Available"
    ).filter(
        Slot.booked_count < Slot.max_capacity
    ).all()

    if request.method == "POST":

        if not active_period:
            flash("Slot creation period is currently closed.", "error")
            return redirect(request.url)

        try:
            slot_date = date.fromisoformat(
                request.form.get("date", "")
            )

            start_time = time.fromisoformat(
                request.form.get("start_time", "")
            )

            end_time = time.fromisoformat(
                request.form.get("end_time", "")
            )

            if start_time >= end_time:
                flash("End time must be after start time.", "error")
                return redirect(request.url)


            slot = Slot(
                examination_id=exam_id,
                examiner_id=examiner.examiner_id,
                booking_date=slot_date,
                period_id=active_period.period_id,
                start_time=start_time,
                end_time=end_time,
                max_capacity=active_period.max_capacity,
                booked_count=0,
                status="Waiting",
                created_by="Examiners"
            )

            db.session.add(slot)
            db.session.commit()

            flash("Slot created successfully. Waiting for admin approval.", "success")

            return redirect(request.url)

        except (ValueError, TypeError):
            db.session.rollback()
            flash("Invalid date or time.", "error")
            return redirect(request.url)

    return render_template(
        "create_as_examiner.html",
        user=user,
        exam=exam,
        examiner=examiner,
        active_period=active_period,
        admin_slots=admin_slots
    )        

@app.route("/examiners/<int:user_id>/examinations/<int:exam_id>/avalibility/<int:slot_id>", methods=["GET", "POST"])        
def choose (user_id, exam_id,slot_id):
    user = User.query.get_or_404(user_id, description="User not found!")
    exams = Examination.query.get_or_404(exam_id)               

    slot = Slot.query.filter_by(
        slot_id=slot_id,
        examination_id=exams.examination_id,    
        examiner_id=None,
        status="Available"
    ).first_or_404()

    if slot.is_available:
        slot.examiner_id = user_id
        slot.status = "Booked"

    db.session.commit()

    flash("Slot assigned successfully!", "success")

    return redirect(url_for(
        "create_st_as_examiner",
        user_id=user_id,
        exam_id=exam_id
    ))

            


    


@app.route(
    "/admin/examination/<int:user_id>/createexaminerslots/<int:examination_id>/<int:examiner_id>",
    methods=["GET", "POST"]
)
def createSlots(user_id, examination_id, examiner_id):

    user = User.query.get_or_404(user_id)

    exams = Examination.query.get_or_404(examination_id)

    examiner = Examiners.query.filter_by(
        examiner_id=examiner_id,
        examination_id=examination_id
    ).first_or_404()

    periods = SlotCreationPeriods.query.filter_by(
        examination_id=examination_id
    ).all()

    if request.method == "POST":

        try:

            period_id = request.form.get("period_id")
            date_str: str | None = request.form.get("date")

            if date_str is not None:    
                slot_date = date.fromisoformat(date_str)            

            start_time = time.fromisoformat(
                request.form.get("start_time")
            )

            end_time = time.fromisoformat(
                request.form.get("end_time")
            )

            status = request.form.get("status") or "Available"

            if start_time >= end_time:
                flash("End time must be after start time.", "error")
                return render_template(
                    "create_slots.html",
                    user=user,
                    exams=exams,
                    examiner=examiner,
                    periods=periods
                )

            period = SlotCreationPeriods.query.filter_by(
                period_id=period_id,
                examination_id=examination_id
            ).first()

            if not period:
                flash("Invalid slot creation period.", "error")
                return redirect(request.url)

            if not (period.start_date <= slot_date <= period.end_date):
                flash("Slot date is outside the allowed period.", "error")
                return redirect(request.url)


            slot = Slot(
                Slot.examination_id=examination_id,
                examiner_id=examiner_id,
                booking_date=slot_date,
                period_id=period.period_id,
                start_time=start_time,
                end_time=end_time,
                max_capacity=period.max_capacity,
                booked_count=0,
                status=status
            )

            db.session.add(slot)
            db.session.commit()

            flash("Examination slot created successfully!", "success")

            return redirect(url_for(
                "viewExaminations"
            ))

        except (ValueError, TypeError):
            db.session.rollback()
            flash("Invalid date or time format.", "error")
            return redirect(request.url)

        except Exception:
            db.session.rollback()
            raise

    return render_template(
        "create_slots.html",
        user=user,
        exams=exams,
        examiner=examiner,
        periods=periods
    )

@app.route ("/admin/students/<int: user_id>/")
def viewStudents (user_id):

    user = User.query.get_or_404(user_id)
    examinations = Examination.query.all()

    query = db.session.query(
        Students.student_id,
        Course.course_id,
        Examination.examination_id,
        BookedSlots.booking_date,
        BookedSlots.status
    ).join(
        BookedSlots,
        Students.student_id == BookedSlots.student_id
    ).join(
        Slot,
        BookedSlots.slot_id == Slot.slot_id
    ).join(
        Examination,
        Slot.examination_id == Examination.examination_id
    ).join(
        Course,
        Examination.course_id == Course.course_id
    )

    if request.method == "POST":

        exam_id = request.form.get("exam_id", "").strip()
        student_id = request.form.get("student_id", "").strip()

        if exam_id:
            query = query.filter(
                Examination.examination_id == int(exam_id)
            )

        if student_id:
            query = query.filter(
                Students.student_id == int(student_id)
            )

    students = query.all()

    return render_template(
        "admin_students.html",
        user=user,
        students=students,
        examinations=examinations
    )


            

def deactivated (user_id):
    
    ui_status = "Inactive"
    return render_template ("deactivated.html", ui_status = ui_status)      

def activated (user_id):

    ui_status="Active"
    repeat (user_id, ui_status)

def repeat (user_id, ui_status):

    return render_template ("activated.html", ui_status=ui_status), {"Refresh": "1; url="""}                      

@app.route("/student/<int: user_id>/")
def studentDashboard (user_id):
    user=User.query.get_or_404 (user_id)

    bookedslots = BookedSlots.query.all ()
    query = db.session.query (Students.student_id,User.user_name,BookedSlots.booking_date, BookedSlots.booking_id).join(BookedSlots, Students.student_id == BookedSlots.student_id).join(Students, User.user_id==Students.student_id) 

    bookings=query.all ()

    return render_template("student_dashboard.html", user=user,bookedslots=bookedslots,bookings=bookings)
   
@app.route("/student/<int:user_id>/slots/", methods=["GET"])
def viewAvailableSlots(user_id):

    user = User.query.get_or_404(user_id)

    student = Students.query.filter_by(
        student_id=user_id
    ).first_or_404()    

    available_slots = db.session.query(
        Slot,
        Examination,
        Course
    ).join(
        Examination,
        Slot.examination_id == Examination.examination_id
    ).join(
        Course,
        Examination.course_id == Course.course_id
    ).filter(
        Slot.examination_id == student.examination_id,
        Slot.booked_count < Slot.max_capacity,
        (Slot.status == "Available") or (Slot.status=="Booked") 
    ).order_by(
        Slot.booking_date,
        Slot.start_time
    ).all()

    return render_template(
        "student_slots.html",
        user=user,
        student=student,
        available_slots=available_slots
    )
    
@app.route("/examiner/<int:user_id>/booked_slots/")
def examiner_slots(user_id):

    user = User.query.get_or_404(user_id)

    booked_slots = db.session.query(
        BookedSlots,
        Slot,
        Examination,
        Course,
        Students,
        User
    ).join(
        Slot,
        BookedSlots.slot_id == Slot.slot_id
    ).join(
        Examination,
        Slot.examination_id == Examination.examination_id
    ).join(
        Course,
        Examination.course_id == Course.course_id
    ).join(
        Students,
        BookedSlots.student_id == Students.student_id       
    ).join(
        User,
        Students.student_id == User.user_id
    ).filter(
        Slot.examiner_id == user_id
    ).order_by(
        BookedSlots.booking_date.desc()
    ).all()

    return render_template(
        "booked_slots.html",
        user=user,
        booked_slots=booked_slots
    )

@app.route("/examiner/<int: user_id>/booked_slots/<int:slot_id>/rubrics", methods=["GET","POST"])
def changeRubrics (user_id, slot_id):
    user = User.query.get_or_404(user_id)
    slot = BookedSlots.query.get_or_404(slot_id)

    s_id = slot.booking_id      
    st=slot.student_id      
    date=slot.slots.date        
    criteria1 = Criteria.query.filter_by (rubric_id=slot.rubric_id).all     ()

    if request.method=="POST":
        r = slot.rubrics
        c_n = r.criteria_name
        criteria = Criteria.query.filter_by(rubric_id=slot.rubric_id).all()
        
        criteria[0].marks_given=request.form.get("marks1") 

        criteria[1].marks_given=request.form.get("marks2") 

        criteria[2].marks_given=request.form.get("marks3")

        db.session.commit ()

        return redirect (url_for("examiner_slots", user_id=user.user_id))                       

    return render_template("changeRubrics.html", criteria=criteria1, user=user, slot=slot)              

@app.route("/student/<int: user_id>/profile_info/", methods=["GET", "POST"])
def view_update_profile (user_id):  
    user = User.query.get_or_404(user_id)

    profile=Profile.query.filter_by(user_id=user.user_id).first_or_404()

    if request.method=="POST":

        profile.full_name=request.form.get("full_name")
        profile.phone_no=request.form.get("phone_no")
        profile.address=request.form.get("address")

        db.session.commit ()

        return redirect(url_for("view_update_profile", user_id=user_id))        

    return render_template ("profile.html", user = user, profile=profile)       

@app.route("/student/<int:user_id/exams/")
def view_assigned_exams(user_id):
        user = User.query.get_or_404(user_id)        

        exams = Examination.query.with_entities(Examination.course_id, Examination.examination_id, Examination.date, Examination.type, Examination.duration, Examination.max_marks).filter(Examination.students.any(student_id = user.user_id)).all() 

        student = Students.query.get_or_404 (user.user_id)

        return render_template ("view_assigned_exams.html", user=user, exams=exams, student = student) 

@app.route("/student/<int:user_id/exams/<int:exam_id>/view")
def view_det(user_id, exam_id):
    user = User.query.get_or_404(user_id)        

    exam = Examination.query.get_or_404(exam_id)

    return render_template ("view_det.html", user=user, exam=exam) 

@app.route("/student/slots/booking/<int: user_id>/<int: exam_id>/", methods = ["GET","POST"])
def confirmation_prompt (user_id, exam_id):

    student=Students.query.get(user_id)
    exam=Examination.query.get(exam_id)
    
    if request.method=="POST":
        selected_button = request.form.get("action")

        if selected_button=="Confirm_Booking":
            return redirect(url_for("student_books", student_id=student.student_id, exam_id=exam.examination_id))           
        if selected_button=="Not_Confirm_Booking":
            return redirect(url_for("viewAvailableSlots", user_id=user_id))

    return render_template("confirmation.html", user_id=user_id, exam_id=exam_id)          

@app.route("/student/slots/cancellation/<int: user_id>/<int: exam_id>/")
def confirmation_prompt_2 (user_id, exam_id):

    student=Students.query.get(user_id)
    exam=Examination.query.get(exam_id)

    if request.method=="POST":
        selected_button = request.form.get("action")

        if selected_button=="Confirm_Cancellation":
            return redirect(url_for("student_cancels", student_id=student.student_id, exam.examination_id))       
    return render_template ("confirmation2.html")

@app.route("/student/<int:student_id/exams/booking/<int: exam_id>")
def student_books (student_id, exam_id):   

    student = Students.query.get_or_404(student_id)        
    exam = Examination.query.get_or_404 (exam_id)

    booked_slot = student.booked_slots
    slot_to_be_confirmed = student.query.filter_by (examination_id = exam.examination_id).all()
    booked_slot=slot_to_be_confirmed[0].booked_slots
    new_status = "Booked_by_student"    
    booked_slot.status=new_status
    
    db.session.commit ()

    return (redirect (url_for("viewAvailableSlots", user_id = student.student_id)))                     

@app.route("/student/<int:student_id/exams/cancellation/<int: exam_id>")
def student_cancels (student_id,exam_id):

    student = Students.query.get_or_404(student_id)        
    exam = Examination.query.get_or_404 (exam_id)

    booked_slot = student.booked_slots
    slot_to_be_canceled_basically = student.query.filter_by (examination_id = exam.examination_id).all()
    booked_slot=slot_to_be_canceled_basically[0].booked_slots
    new_status = "Canceled_By_Student"
    booked_slot.status = new_status

    db.session.commit()

    return (redirect(url_for("viewAvailableSlots", user_id = student.student_id)))          