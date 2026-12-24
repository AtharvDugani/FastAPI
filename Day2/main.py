from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
app = FastAPI()

class Student(BaseModel):
    name:str
    email:str
    course:str

class UpdateStudent(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None

def format_student(student):
    return {
        "id": str(student["_id"]),
        "name": student["name"],
        "email": student["email"],
        "course": student["course"]
    }

# Following code Establishes Client connection and connecting with the database
client = MongoClient("mongodb://localhost:27017")
db = client["student_db"]
student_collection = db["students"]

@app.get("/")
def home():
    return{
        "message":"Wellcome back"
    }
@app.post("/students")
def create_student(student:Student):
    # student_data = student.model_dump()

    result = student_collection.insert_one({
        "name":student.name,
        "email":student.email,
        "course":student.course
    })
    return {
        "message":"Student created successfully",
        "status" : str(result.inserted_id)
    }
@app.get("/students")
def get_students():
    students = student_collection.find()
    result = []
    for student in students:
        student['_id'] = str(student['_id'])
        result.append(student)
    return result
@app.get("/students/{student_id}")
def get_one(student_id: str):
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student = student_collection.find_one({"_id":ObjectId(student_id)})   
    if student is None:
        raise HTTPException(
            status_code=404,
            detail = "Student not found"
        )
    return format_student(student)


@app.put("/students/{student_id}")
def update_student(student_id: str, student:UpdateStudent):

    if not ObjectId.is_valid(student_id):
            raise HTTPException(
                status_code=400,
                detail="Invalid student ID"
            )
    student_data = student.model_dump()

    student_collection.update_one(
        {"_id":ObjectId(student_id)},
        {"$set": student_data}
    )
    if student is None:
        raise HTTPException(
            status_code = 404,
            detail = "Student not found"
        )
    return{
        "message":"Student updated successfully"
    }
@app.patch("/students/{student_id}")
def update(student_id: str, student:UpdateStudent):
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )
    existing_student = student_collection.find_one({"_id":ObjectId(student_id)})
    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="student not found"
        )
    if student.name is not None:
        student_collection.update_one(
            {"_id":ObjectId(student_id)},
            {"$set":{"name":student.name}}
            )
    if student.email is not None:
        student_collection.update_one(
            {"_id":ObjectId(student_id)},
            {"$set":{"email":student.email}}
            )
    if student.course is not None:
        student_collection.update_one(
            {"_id":ObjectId(student_id)},
            {"$set":{"course":student.course}}
            )
    return{
        "message":"Student updated successfully!"
    }
@app.get("/health")
def health():
    try:
        client.admin.command("ping")
        return{
            "message":"MongoDB connected successfully"
        }
    except Exception as e:
        return{
            "message":"MongoDB connection Failed",
            "error" : str(e)
        }
    # return {
    #     "Status":"Connected",
    #     "message":"Connected successflly"
    # }