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

@app.route ("/admin/courses", methods=["GET"])
def viewCourses ():
    courses = db.session.execute(db.select(Course)).scalars().all()
    return render_template("admin_courses.html", courses=courses)  

@app.route ("/admin/courses/<int:course_id>/update", methods=["GET","POST"])
def editCourses(course_id):
    course=Course.get_or_404(course_id)
    if request.method == "POST":
          new_cc=request.form.get("course_code") 
          new_name=request.form.get("course_name")
          new_description = request.form.get("description")
          new_status = request.form.getlist("status")
          new_date_started = request.form.get("date")
          new_instructor=request.form.get("instructor")
    
    return render_template(course)       

@app.route ("/admin/courses/add", methods=["GET","POST"])
def addCourses ():         
    pass






@app.route ("/admin/courses/<int:course_id>/delete", methods=["GET", "POST"])
def deleteCourse (course_id):
    pass



@app.route ("/admin/examiners")
def viewExaminers():
    pass

@app.route ("/admin/examinations")
def viewExaminations ():
    pass


@app.route("/admin/examinations/addexams")
def addExaminations ():
    pass


@app.route ("/admin/examinations/delete/<int: examination_id>")
def deleteExaminations (examination_id):
    pass

@app.route ("/admin/examination/edit/<int: examination_id>") 
def editExaminations (examination_id):              
    pass

@app.route("/admin/examination/editrubrics<int: examination_id>") 
def editRubrics(examination_id):    
    pass

def escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

@app.route("/search")
def search():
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

