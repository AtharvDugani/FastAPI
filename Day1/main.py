from fastapi import FastAPI, HTTPException
import mysql.connector
from pydantic import BaseModel

def get_db_connection():
    connection = mysql.connector.connect(
        host = "localhost",
        user = "root",
        password = "admin@123",
        database = "student_db"
    )
    return connection

app = FastAPI()

@app.get("/")
def home():
    return {"message: Wellcome to FastAPI"}

# This class will be used for any method except patch like{put, get, post}
class Students(BaseModel):
    name:str
    email:str
    course:str
# This class will only be used for patch method 
class StudentUpdate(BaseModel):
    name:str | None = None
    email:str | None = None
    course:str | None = None

# following endpoint will be used to add or create the new student using create_student() method
@app.post("/students", status_code=201)
def create_student(student:Students):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        insert into student(name, email, course)
        values(%s,%s,%s)
    """
    values = (
        student.name,
        student.email,
        student.course
    )
    cursor.execute(query, values)
    connection.commit()

    student_id = cursor.lastrowid
    cursor.close()
    connection.close()
    return{
        "Status":"student created successfully",
        "student_id":student_id
    }
#following endpoint will be used to get detail of all the students in the database
@app.get("/students")
def get_student():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "select * from student"

    cursor.execute(query)

    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "student":students
    }
@app.get("/students/{student_id}")
def get_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "select * from student where id = %s"

    cursor.execute(query,(student_id,))
    student = cursor.fetchone()
    cursor.close()
    connection.close()
    if student is None:
        raise HTTPException (
            status_code = 404,
            detail = "Student not found"
        )
    return student

@app.put("/students/{student_id}")
def update_student(student_id: int, student:Students):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        update student
        set name=%s, email=%s, course=%s
        where id = %s
    """
    values = (
        student.name,
        student.email,
        student.course,
        student_id
    )
    cursor.execute(query, values)
    connection.commit()
    update_row = cursor.rowcount
    cursor.close()
    connection.close()
    if update_row == 0:
        raise HTTPException (
            status_code = 404,
            detail = "Student not found"
        )
    return{
        "message":"Student updated successfully"
    }

@app.patch("/students/{student_id}")
def upate_student(student_id:int, student:StudentUpdate):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("select * from student where id=%s",(student_id,))
    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()
        raise HTTPException(
            status_code=404,
            detail = "student not found"
        )
    if student.name is not None:
        cursor.execute("update student set name=%s where id=%s",(student.name, student_id))
    if student.email is not None:
        cursor.execute("update student set email=%s where id=%s",(student.email, student_id))
    if student.course is not None:
        cursor.execute("update student set course=%s where id=%s",(student.course, student_id))
    connection.commit()
    cursor.close()
    connection.close()
    return{
        "message":"Student details updated successfully"
    }  
@app.delete("/students/{student_id}")
def delete_student(student_id:int):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = "delete from student where id =%s"
    cursor.execute(query,(student_id,))
    connection.commit()
    deleted_row = cursor.rowcount

    cursor.close()
    connection.close()
    if deleted_row == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    return{
        "message":"Student deleted successfully"
    }
@app.get("/health")
def headlth():
    try:
        connection = get_db_connection()
        if connection.is_connected():
            connection.close()

            return {
                "status":"Success",
                "message":"MySQL connect succcessfully"
                }
    except mysql.connector.Error as error:
        return {
            "status":"error",
            "message":str(error)
        }




    