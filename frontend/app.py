import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Task Management System", layout="centered")

st.title("✅ Task Management System")

# --- Add Task ---
st.subheader("Add a new task")
with st.form("task_form"):
    title = st.text_input("Title", max_chars=100)
    description = st.text_area("Description")
    completion_flag = st.checkbox("Mark as completed", value=False)  # 👈 NEW
    submitted = st.form_submit_button("Add Task")
    if submitted:
        if len(title) < 3:
            st.error("Title must be at least 3 characters long")
        else:
            res = requests.post(f"{API_URL}/tasks/", json={
                "title": title,
                "description": description,
                "completion_flag": completion_flag  # 👈 use user's choice
            })
            if res.status_code == 201:
                st.success("Task added successfully ✅")
            else:
                st.error(f"Error: {res.text}")

# --- Display Tasks ---
st.subheader("All Tasks")
filter_completed = st.selectbox("Filter by status", ["All", "Completed", "Not Completed"])

if filter_completed == "All":
    res = requests.get(f"{API_URL}/tasks/")
elif filter_completed == "Completed":
    res = requests.get(f"{API_URL}/tasks/?completed=true")
else:
    res = requests.get(f"{API_URL}/tasks/?completed=false")

if res.status_code == 200:
    tasks = res.json()
    if not tasks:
        st.info("No tasks found.")
    else:
        for task in tasks:
            with st.expander(f"{task['title']} (ID: {task['id']})"):
                st.write(f"**Description:** {task['description']}")
                st.write(f"**Completed:** {'✅ Yes' if task['completion_flag'] else '❌ No'}")

                # Update completion (toggle both ways)
                if task["completion_flag"]:
                    if st.button(f"Mark Incomplete ⏪", key=f"undo-{task['id']}"):
                        update_res = requests.put(
                            f"{API_URL}/tasks/{task['id']}",
                            json={"completion_flag": False}
                        )
                        if update_res.status_code == 200:
                            st.success("Task marked as incomplete")
                            st.rerun()
                else:
                    if st.button(f"Mark Completed ✅", key=f"done-{task['id']}"):
                        update_res = requests.put(
                            f"{API_URL}/tasks/{task['id']}",
                            json={"completion_flag": True}
                        )
                        if update_res.status_code == 200:
                            st.success("Task marked as completed")
                            st.rerun()


                # Edit task
                new_title = st.text_input("Edit Title", value=task["title"], key=f"title-{task['id']}")
                new_desc = st.text_area("Edit Description", value=task["description"], key=f"desc-{task['id']}")
                if st.button("Update Task ✏️", key=f"update-{task['id']}"):
                    update_res = requests.patch(
                        f"{API_URL}/update_title/{task['id']}",
                        json={"title": new_title, "description": new_desc}
                    )
                    if update_res.status_code == 200:
                        st.success("Task updated successfully")
                        st.rerun()


                # Delete task
                if st.button("Delete Task 🗑️", key=f"delete-{task['id']}"):
                    del_res = requests.delete(f"{API_URL}/tasks/{task['id']}")
                    if del_res.status_code == 204:
                        st.success("Task deleted successfully")
                        st.rerun()

else:
    st.error("Could not fetch tasks from API")
