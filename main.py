from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import random

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Simulated database
# Simulated user database with additional fields
users = {
    "admin": {
        "password": "1234",
        "email": "admin@example.com",
        "full_name": "Administrator",
        "phone": "0123456789",
        "dob": "1990-01-01",
        "balance": 10000000,
        "transactions": []
    }
}

fees = {"TDTU001": 5000000}
otp_store = {}

@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    # Validate credentials
    if username in users and users[username]["password"] == password:
        response = RedirectResponse(url="/payment", status_code=303)
        # set a simple cookie to identify the user (for demo only)
        response.set_cookie("user", username, httponly=True)
        return response

    # On failure, re-render login page with an error message
    return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid username or password"})

@app.get("/payment", response_class=HTMLResponse)
async def payment_page(request: Request):
    username = request.cookies.get("user")
    if not username or username not in users:
        # Not logged in
        return RedirectResponse(url="/", status_code=303)

    user = users[username]
    return templates.TemplateResponse("payment.html", {"request": request, "user": user, "username": username, "fees": fees})

@app.post("/send_otp")
async def send_otp(request: Request, student_id: str = Form(...)):
    # Ensure user is logged in
    username = request.cookies.get("user")
    if not username or username not in users:
        return {"message": "Not authenticated"}

    otp = random.randint(100000, 999999)
    otp_store[student_id] = otp
    # In a real app you'd send OTP via SMS/Email. Here we print for testing.
    print(f"Simulated OTP for {student_id}: {otp}")
    return {"message": "OTP sent successfully!"}

@app.post("/verify_otp")
async def verify_otp(request: Request, student_id: str = Form(...), otp: int = Form(...)):
    username = request.cookies.get("user")
    if not username or username not in users:
        return {"message": "Not authenticated"}

    if otp_store.get(student_id) == otp:
        # Optionally, record a transaction for the user (demo)
        users[username]["transactions"].append({"student_id": student_id, "amount": fees.get(student_id, 0)})
        return RedirectResponse(url="/success", status_code=303)
    return {"message": "Invalid OTP"}


@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user")
    return response

@app.get("/success", response_class=HTMLResponse)
async def success_page(request: Request):
    username = request.cookies.get("user")
    if not username or username not in users:
        return RedirectResponse(url="/", status_code=303)

    user = users[username]
    return templates.TemplateResponse("success.html", {"request": request, "user": user, "username": username})
