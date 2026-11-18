from flask import Flask
from backend.models import *


app=None

def initial_setup():
    app=Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///quiz_data.sqlite3" 
    app.app_context().push()
    # database setup
    # API setup(optional)
    print("Examination Management app started...") 
    return app 


app=initial_setup() # call the above function


from backend.controller import *

if __name__=="__main__":
    app.run(debug=True)