# FlyRank W2 A1 - To-Do List API

This is a simple CRUD API built with Python and FastAPI that manages an in-memory to-do list.

## How to Run It
1. Install requirements: `pip install fastapi uvicorn`
2. Start the server: `uvicorn main:app --reload`
3. View the documentation at: `http://localhost:8000/docs`

## Endpoints

| CRUD Operation | HTTP Method | Endpoint | Meaning |
|---|---|---|---|
| Read | GET | `/` | API details |
| Read | GET | `/health` | Health check |
| Read | GET | `/tasks` | List all tasks |
| Read | GET | `/tasks/{id}` | Get one specific task |
| Create | POST | `/tasks` | Add a new task |
| Update | PUT | `/tasks/{id}` | Update a task's title or status |
| Delete | DELETE | `/tasks/{id}` | Remove a task |

## Swagger UI Screenshot
![Swagger UI Screenshot](./swagger.png) 
*(Make sure the filename above matches the screenshot you saved!)*

## Sample Request
Here is a curl request to get all tasks:
```bash
<PASTE CURL HERE OUTPUT YOUR>