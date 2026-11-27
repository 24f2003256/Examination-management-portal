from flask import render_template,request,redirect,url_for  
from flask import current_app as app
from backend.models import *
from sqlalchemy import String, Text, Unicode, UnicodeText, or_, select 

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def user_login():

    if request.method == "POST":

        # Get data from the form
        mailid = request.form.get("username")
        pwd = request.form.get("password")

        #print("Email/Username:", mailid)
        #print("Password received:", bool(pwd))
        user=User.query.filter_by(mailid=mailid,password=pwd).first()
        if user and user.role==2:
            return redirect(url_for('user_dashboard',user_id=user.id))
        elif user and user.role==1:
            return redirect(url_for('admin_dashboard', user_id=user.id)) 

    return render_template("login.html",err_msg='Incorrect credentials')

@app.route("/admin/<int:user_id>",methods=["GET","POST"])
def admin_dashboard(user_id):
    user=User.query.get_or_404(user_id) 
    courses=Course.query.all()
    depts=Departments.query.all()
    instructors=Instructors.query.all()
    return render_template("admin_dashboard.html",user=user,courses=courses, depts=depts, instructors=instructors) 

@app.route ("/admin/courses/<int:user_id>", methods=["GET"])
def viewCourses ():
    courses = db.session.execute(db.select(Course)).scalars().all()
    return render_template("admin_courses.html", courses=courses)  

@app.route ("/admin/courses/<int:course_id>/update", methods=["GET","POST"]) 
def editCourses(course_id):
    course=Course.query.get_or_404(course_id)
    if request.method == "POST":
          new_cc=request.form.get("course_code") 
          new_name=request.form.get("course_name") 
          new_description = request.form.get("description")
          new_status = request.form.getlist("status")
          new_date_started = request.form.get("date")
          new_instructor=request.form.get("instructor")
 
    
    return render_template(course)       

@app.route ("/admin/courses/add/<int:user_id>", methods=["GET","POST"])
def addCourses (user_id):         
    user=User.query.get_or_404(user_id)
    # new_course = Course (course_code=request.form.get('course_code'), course_name=request.form.get('course_name'), description=request.form.get ('description'), status=request.form.getlist('status'), date_started=request.form.get ('date_started'), instructor_id=request.form.get ('instructor_id'))

    if request.method=='POST':
        new_course = Course (course_code=request.form.get('course_code'), course_name=request.form.get('course_name'), description=request.form.get ('description'), status=request.form.getlist('status'), date_started=request.form.get ('date_started'), instructor_id=request.form.get ('instructor_id'))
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

        return redirect (url_for ("viewCourses"), user=user) 

    else:
        return render_template ("admin_courses.html", user_id=user_id) # ?? 







@app.route ("/admin/courses/<int: user_id>/<int:course_id>/delete", methods=["GET", "POST"])
def deleteCourse (user_id, course_id): 
    user = User.query.get_or_404(user_id) 
    course = Course.query.get_or_404 (course_id) 

    db.session.delete (course)
    db.session.commit()
    return redirect(url_for("viewCourses", user_id=user.id))    


    



@app.route ( "/admin/examiners/<int: user_id>" )
def viewExaminers(user_id):
    user=User.query.get_or_404(user_id) 
      
    examiners = Examiners.query.all() 

    return render_template ("admin_examiners.html", user=user, examiners=examiners)   

    

@app.route ("/admin/examinations/<int: user_id>")
def viewExaminations (user_id):
    user=User.query.get_or_404(user_id) 

    examinations = Examination.query.all()

    return render_template ("", ,)                                                          


@app.route("/admin/examinations/<int: user_id>/addexams")
def addExaminations (user_id):
    pass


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
        


    


@app.route("/admin/examination/<int: user_id>/editrubrics<int: examination_id>") 
def editRubrics(user_id, examination_id):    
    pass

def escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

@app.route("/search<int: user_id>")
def search(user_id): 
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

