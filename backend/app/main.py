from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from db.session import get_db

get_db()

app = FastAPI()



class User(BaseModel):
    id: int
    username: str
    password: str

class Comment(BaseModel):
    id: int
    project_id: int
    content: str
    author: User

class Project(BaseModel):
    id: int
    title: str
    description: str = None
    youtube_link: str = None
    github_link: str = None
    project_imagem: str = None
    comment: list[Comment] = []

# Projects
@app.get("/projects/{project_id}")
async def get_project(project_id: int, db: Session = Depends(get_db)) -> Project:
    return Project(id=project_id, title=f"Project {project_id}", description="This is a sample project")

@app.post("/projects/")
async def create_project(name: str):
    return {"message": f"Project '{name}' created successfully"}

@app.delete("/projects/{project_id}")
async def delete_project(project_id: int):
    return {"message": f"Project with ID {project_id} deleted successfully"}

@app.put("/projects/{project_id}")
async def update_project(project_id: int, name: str):
    return {"message": f"Project with ID {project_id} updated successfully"}

# Comments
@app.get("/comments/{project_id}")
async def get_comments(project_id: int):
    return {"project_id": project_id, "comments": []}

@app.post("/comments/{project_id}")
async def add_comment(project_id: int, comment: str):
    return {"message": f"Comment added to project with ID {project_id}"}

@app.delete("/comments/{project_id}/{comment_id}")
async def delete_comment(project_id: int, comment_id: int):
    return {"message": f"Comment with ID {comment_id} deleted from project with ID {project_id}"}

@app.put("/comments/{project_id}/{comment_id}")
async def update_comment(project_id: int, comment_id: int, comment: str):
    return {"message": f"Comment with ID {comment_id} updated in project with ID {project_id}"}

#Login
@app.get("/login/")
async def login(username:str, password:str):
    if username == "admin" and password == "password":
        return {"message": "Login successful"}
    else:
        return {"message": "Invalid credentials"}
    
