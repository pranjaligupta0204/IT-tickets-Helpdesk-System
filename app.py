import streamlit as st
import requests

API_URL = "http://localhost:8080"

st.set_page_config(page_title ="IT Desk - SPOG.AI", layout = "centered")


if "token" not in st.session_state:
    st.session_state.token = None
    st.session_state.thread_id = None
    st.session_state.messages =[]

def auth_headers():
    return {"Authorization" : f"Bearer {st.session_state.token}"}

# one time run 
if not st.session_state.token :
    st.title("IT Desk")
    st.caption("Sign in to talk to the IT helpdesk assistant")

    tab_login, tab_signup = st.tabs(["Login","Sign up"])

    with tab_login:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password",type="password",key="login_pw")
        if st.button("Login",type="primary",use_container_width=True):
            r = requests.post(f"{API_URL}/auth/login",json={"email":email,"password":password})
            if r.status_code == 200:
                st.session_state.token = r.json()["access_token"]
                st.rerun()
            else:
                st.error(r.json().get("detail","Login failed"))

    with tab_signup:
        employee_id = st.text_input("Employee ID")
        name = st.text_input("Name (optional)")
        email_s = st.text_input("Email", key = "signup_email")
        pw_s = st.text_input("Password",type ="password",key ="signup_pw")
        if st.button("Create account",type ="primary",use_container_width =True):
            r = requests.post(
                f"{API_URL}/auth/signup",
                json ={"employee_id":employee_id,"email":email_s,"password":pw_s,"name":name or None},
            )

            if r.status_code ==200:
                st.session_state.token = r.json()["access_token"]
                st.rerun()
            else:
                st.error(r.json().get("detail","Signup failed"))

else:
    col1, col2 = st.columns([5,1])
    with col1:
        st.title("IT Helpdesk Assistant")
    with col2:
        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"],avatar = None ):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Describe you issue..."):
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                r = requests.post(
                    f"{API_URL}/chat",
                    json={"message":prompt, "thread_id":st.session_state.thread_id},
                    headers=auth_headers(),
                )

            if r.status_code == 200:
                data = r.json()
                st.session_state.thread_id = data.get("thread_id")

                if data["status"] == "ticket_created":
                    t = data["ticket"]
                    reply = (
                        f"**Ticket {t['ticket_id']} created**\n\n"
                        f"**Category:** {t['category']}\n\n"
                        f"**Sub-category:** {t['subcategory']}\n\n"
                        f"**Priority:** {t['priority']}\n\n"
                        f"**Summary:** {t['summary']}\n\n"
                        f"**Description:** {t['description']}"
                        )
                else:
                    reply = data["message"]

                st.markdown(reply)
                # storing thread info for future use
                st.session_state.messages.append({"role" : "assistant","content":reply})
            
            elif r.status_code == 401:
                st.error("Session expired, please log in again.")
                st.session_state.token = None
                st.rerun()
            else : 
                st.error(r.json().get("detail","Something went wrong"))
