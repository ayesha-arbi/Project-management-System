import streamlit as st


# Data Structures: Node + LinkedList

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def add(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node

    def remove(self, index):
        if not self.head:
            return False
        if index == 0:
            self.head = self.head.next
            return True
        current = self.head
        prev = None
        count = 0
        while current and count != index:
            prev = current
            current = current.next
            count += 1
        if current:
            prev.next = current.next
            return True
        return False

    def edit(self, index, new_data):
        current = self.head
        count = 0
        while current:
            if count == index:
                current.data = new_data
                return True
            current = current.next
            count += 1
        return False

    def get_all(self):
        items = []
        current = self.head
        while current:
            items.append(current.data)
            current = current.next
        return items



# Project Class (Each project has its own Task LinkedList)

class Project:
    def __init__(self, name):
        self.name = name
        self.tasks = LinkedList()



# Streamlit UI

st.set_page_config(page_title="Project Manager", page_icon="📁")
st.title("📁 Project Manager")

# Initialize main Project LinkedList
if "projects" not in st.session_state:
    st.session_state.projects = LinkedList()
if "selected_project" not in st.session_state:
    st.session_state.selected_project = None

# Fetch all projects
projects = st.session_state.projects.get_all()


# Section: Add New Project

st.subheader("➕ Add a New Project")
new_project = st.text_input("Enter project name:")

if st.button("Add Project"):
    if new_project.strip() != "":
        st.session_state.projects.add(Project(new_project))
        st.success(f"Project '{new_project}' added successfully!")
        st.rerun()
    else:
        st.warning("Please enter a valid project name.")

st.divider()


# Section: Display All Projects

st.subheader("📂 Projects")

if projects:
    for i, project in enumerate(projects):
        with st.expander(f"📁 {project.name}", expanded=False):
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**Project {i+1}:** {project.name}")
            with col2:
                if st.button("✏️ Edit", key=f"edit_proj_{i}"):
                    st.session_state.edit_proj_index = i
                    st.session_state.edit_proj_value = project.name
            with col3:
                if st.button("🗑️ Remove", key=f"remove_proj_{i}"):
                    st.session_state.projects.remove(i)
                    st.success("Project removed successfully!")
                    st.rerun()

            # Edit Project Section
            if "edit_proj_index" in st.session_state and st.session_state.edit_proj_index == i:
                new_name = st.text_input(
                    "Edit project name:",
                    value=st.session_state.edit_proj_value,
                    key=f"edit_proj_input_{i}",
                )
                col_save, col_cancel = st.columns(2)
                if col_save.button("💾 Save", key=f"save_proj_{i}"):
                    st.session_state.projects.edit(i, Project(new_name))
                    st.success("Project updated successfully!")
                    del st.session_state.edit_proj_index
                    del st.session_state.edit_proj_value
                    st.rerun()
                if col_cancel.button("❌ Cancel", key=f"cancel_proj_{i}"):
                    del st.session_state.edit_proj_index
                    del st.session_state.edit_proj_value
                    st.rerun()

            
            # Tasks Section inside each project
            
            st.write("### 🧩 Tasks in this Project")

            tasks = project.tasks.get_all()
            new_task = st.text_input("Add a task:", key=f"task_input_{i}")
            if st.button("Add Task", key=f"add_task_{i}"):
                if new_task.strip():
                    project.tasks.add(new_task)
                    st.success(f"Task '{new_task}' added to project '{project.name}'!")
                    st.rerun()
                else:
                    st.warning("Please enter a valid task name.")

            if tasks:
                for t_index, task in enumerate(tasks):
                    colt1, colt2, colt3 = st.columns([3, 1, 1])
                    colt1.write(f"{t_index+1}. {task}")

                    # Edit task
                    if colt2.button("✏️ Edit", key=f"edit_task_{i}_{t_index}"):
                        st.session_state.edit_task_index = (i, t_index)
                        st.session_state.edit_task_value = task

                    # Remove task
                    if colt3.button("❌ Remove", key=f"remove_task_{i}_{t_index}"):
                        project.tasks.remove(t_index)
                        st.rerun()

                # Edit task UI
                if "edit_task_index" in st.session_state and st.session_state.edit_task_index[0] == i:
                    st.write("---")
                    edited_task = st.text_input(
                        "Edit task name:",
                        value=st.session_state.edit_task_value,
                        key=f"edit_task_input_{i}"
                    )
                    col_s, col_c = st.columns(2)
                    if col_s.button("💾 Save Changes", key=f"save_task_{i}"):
                        proj_i, task_i = st.session_state.edit_task_index
                        projects[proj_i].tasks.edit(task_i, edited_task)
                        st.success("Task updated successfully!")
                        del st.session_state.edit_task_index
                        del st.session_state.edit_task_value
                        st.rerun()

                    if col_c.button("❌ Cancel", key=f"cancel_task_{i}"):
                        del st.session_state.edit_task_index
                        del st.session_state.edit_task_value
                        st.rerun()

            else:
                st.info("No tasks yet for this project.")

else:
    st.info("No projects added yet. Add one above to get started!")

st.divider()
st.caption("Built with ❤️ using Streamlit")
