from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, EmailStr
from typing import Optional

app = FastAPI()

students = [
    {
        "id": 1,
        "code": "SV001",
        "name": "Nguyen Van A",
        "email": "a@gmail.com",
        "age": 20,
    },
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18},
]


class StudentCreate(BaseModel):
    code: str
    name: str
    email: EmailStr
    age: int


@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate):
    # Kiểm tra trùng code hoặc email
    for s in students:
        if s["code"] == student.code:
            raise HTTPException(status_code=400, detail="Student code already exists")
        if s["email"] == student.email:
            raise HTTPException(status_code=400, detail="Email already exists")
    new_student = {
        "id": len(students) + 1,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age,
    }
    students.append(new_student)
    return {"message": "Student created successfully", "data": new_student}


@app.get("/students")
def list_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None),
    max_age: Optional[int] = Query(None),
):
    result = students
    if keyword:
        result = [
            s
            for s in result
            if keyword.lower() in s["name"].lower()
            or keyword.lower() in s["code"].lower()
            or keyword.lower() in s["email"].lower()
        ]
    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]
    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]
    return {"data": result}


@app.get("/students/{student_id}")
def get_student(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"data": student}


@app.put("/students/{student_id}")
def update_student(student_id: int, student: StudentCreate):
    existing_student = next((s for s in students if s["id"] == student_id), None)
    if not existing_student:
        raise HTTPException(status_code=404, detail="Student not found")
    # Kiểm tra trùng code/email với học viên khác
    for s in students:
        if s["code"] == student.code and s["id"] != student_id:
            raise HTTPException(status_code=400, detail="Student code already exists")
        if s["email"] == student.email and s["id"] != student_id:
            raise HTTPException(status_code=400, detail="Email already exists")
    existing_student.update(
        {
            "code": student.code,
            "name": student.name,
            "email": student.email,
            "age": student.age,
        }
    )
    return {"message": "Student updated successfully", "data": existing_student}


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    students.remove(student)
    return {"message": "Student deleted successfully"}
