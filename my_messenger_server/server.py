import json
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI()
DB_FILE = "database.json"

# Создаем базу данных, если файла нет
if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w") as f:
        json.dump({"users": {}, "messages": []}, f)


def load_db():
    with open(DB_FILE, "r") as f:
        return json.load(f)


def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


class UserAuth(BaseModel):
    email: str
    password: str


class Message(BaseModel):
    sender: str
    receiver: str
    text: str


@app.post("/register")
def register(user: UserAuth):
    db = load_db()
    if user.email in db["users"]:
        raise HTTPException(status_code=400, detail="Почта уже занята")
    db["users"][user.email] = user.password
    save_db(db)
    return {"status": "Успешная регистрация"}


@app.post("/login")
def login(user: UserAuth):
    db = load_db()
    if (
        user.email not in db["users"]
        or db["users"][user.email] != user.password
    ):
        raise HTTPException(status_code=400, detail="Неверные данные")
    return {"status": "Успешный вход"}


@app.post("/send")
def send_message(msg: Message):
    db = load_db()
    db["messages"].append(msg.dict())
    save_db(db)
    return {"status": "Отправлено"}


@app.get("/history")
def get_history():
    db = load_db()
    return db["messages"]


if __name__ == "__main__":
    # Запуск сервера на локальном компьютере
    uvicorn.run(app, host="0.0.0.0", port=8000)
