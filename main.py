from fastapi import FastAPI, HTTPException , Depends
from .schemas import ChatIn, SignupRequest, LoginRequest, TokenOut
from .graph import compiled_graph
from .mongo import(
    create_user,
    get_user_by_email,  
    create_ticket, 
    log_email,
)

from .auth import create_access_token,get_current_user, verify_password, hash_password
# from .emailer import send_ticket_email
from .redis_chat import add_message, new_thread_id, save_pending_draft, get_pending_draft, clear_pending_draft

app = FastAPI(title="AI Helpdesk",
    swagger_ui_parameters={"persistAuthorization": True},
)

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/auth/signup", response_model=TokenOut)
def signup(payload: SignupRequest):
    if get_user_by_email(payload.email):
        raise HTTPException(status_code=400, detail="An account with that email already exists.")
    hashed = hash_password(payload.password)
    try:
        user = create_user(payload.employee_id, payload.email, hashed, payload.name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    token = create_access_token({"employee_id": user["employee_id"], "email": user["email"]})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/auth/login", response_model=TokenOut)
def login(payload: LoginRequest):
    user = get_user_by_email(payload.email)
    if not user or not verify_password(payload.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = create_access_token({"employee_id": user["employee_id"], "email": user["email"]})
    return {"access_token": token, "token_type": "bearer"}


@app.post("/chat")
def chat(payload: ChatIn, current_user: dict = Depends(get_current_user)):
    try:
        employee_id = current_user["employee_id"]
        email = current_user["email"]
        thread_id = payload.thread_id or new_thread_id()

        pending = get_pending_draft(employee_id, thread_id)

        if pending:
            msg = payload.message.strip().lower()
            add_message(employee_id, thread_id, "user", payload.message)

            if msg in ("yes", "y"):
                ticket = create_ticket(employee_id=employee_id, email=email, draft=pending)
                clear_pending_draft(employee_id, thread_id)

                add_message(employee_id, thread_id, "assistant", f"Ticket {ticket['ticket_id']} created: {ticket['summary']}")

                return {
                    "status": "ticket_created",
                    "ticket_id": ticket["ticket_id"],
                    "ticket": ticket,
                    "thread_id": thread_id,
                }
            else:
                clear_pending_draft(employee_id, thread_id)
                return {
                    "status": "cancelled",
                    "message": "Okay, ticket discarded. Tell me more about the issue.",
                    "thread_id": thread_id,
                }

        add_message(employee_id, thread_id, "user", payload.message)

        result = compiled_graph.invoke({
            "employee_id": employee_id,
            "email": email,
            "thread_id": thread_id,
            "message": payload.message,
        })

        if not result.get("is_it_related", True):
            add_message(employee_id, thread_id, "assistant", result["final_response"])
            return {
                "status": "rejected",
                "message": result["final_response"],
                "thread_id": thread_id,
            }

        if result.get("needs_clarification", False):
            add_message(employee_id, thread_id, "assistant", result["final_response"])
            return {
                "status": "needs_clarification",
                "message": result["final_response"],
                "thread_id": thread_id,
            }

        save_pending_draft(employee_id, thread_id, result["draft"])
        add_message(employee_id, thread_id, "assistant", result["final_response"])
        return {
            "status": "awaiting_approval",
            "message": result["final_response"],
            "thread_id": thread_id,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)