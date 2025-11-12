import streamlit as st

# 🌿 Title Section
st.set_page_config(page_title="Multiple Profiles Feature", layout="wide")
st.title("🌿 Project Management System - Multiple Profiles")

# ✅ Initialize session state for profiles (keeps data alive while app is running)
if "profiles" not in st.session_state:
    st.session_state["profiles"] = []

# 💡 Linked List Implementation (DSA Concept)
class Node:
    def __init__(self, name, email, role):
        self.name = name
        self.email = email
        self.role = role
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None

    def add_profile(self, name, email, role):
        new_node = Node(name, email, role)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node

    def get_profiles(self):
        profiles = []
        current = self.head
        while current:
            profiles.append({
                "name": current.name,
                "email": current.email,
                "role": current.role
            })
            current = current.next
        return profiles

# 🌱 Create LinkedList object (used for simulation)
linked_list = LinkedList()

# 🧭 Sidebar Navigation
st.sidebar.header("🔗 Profile Options")
action = st.sidebar.radio(
    "Select Action",
    ("Add New Profile", "View All Profiles", "Open Dashboard")
)

# ================================
# 🟢 ADD NEW PROFILE SECTION
# ================================
if action == "Add New Profile":
    st.subheader("➕ Add a New Profile")

    full_name = st.text_input("Enter Full Name")
    email = st.text_input("Enter Email")
    role = st.selectbox("Select Role", ["Admin", "Project Manager", "Developer", "Client"])

    if st.button("Add Profile"):
        if full_name and email:
            # Add to Linked List (DSA logic)
            linked_list.add_profile(full_name, email, role)

            # Add to session memory (so Streamlit remembers)
            st.session_state["profiles"].append({
                "name": full_name,
                "email": email,
                "role": role
            })

            st.success(f"✅ Profile for {full_name} added successfully as {role}!")
        else:
            st.warning("Please fill in all fields before adding the profile.")

# ================================
# 👥 VIEW ALL PROFILES SECTION
# ================================
elif action == "View All Profiles":
    st.subheader("👥 All Registered Profiles")

    if len(st.session_state["profiles"]) == 0:
        st.info("No profiles added yet.")
    else:
        for i, profile in enumerate(st.session_state["profiles"], start=1):
            st.write(f"**{i}. Name:** {profile['name']} | **Email:** {profile['email']} | **Role:** {profile['role']}")

# ================================
# 📊 DASHBOARD SECTION
# ================================
elif action == "Open Dashboard":
    st.subheader("📊 Profile Dashboard")

    if len(st.session_state["profiles"]) == 0:
        st.info("No profiles to open in dashboard.")
    else:
        selected_name = st.selectbox(
            "Select Profile to View Dashboard",
            [p["name"] for p in st.session_state["profiles"]]
        )

        selected_profile = next((p for p in st.session_state["profiles"] if p["name"] == selected_name), None)

        if selected_profile:
            st.markdown(f"### 🧑 Profile Dashboard for **{selected_profile['name']}**")
            st.write(f"📧 **Email:** {selected_profile['email']}")
            st.write(f"🧩 **Role:** {selected_profile['role']}")

            # Role-based message
            if selected_profile["role"] == "Admin":
                st.info("🛠️ You can manage all projects and users.")
            elif selected_profile["role"] == "Project Manager":
                st.info("📁 You can create and assign new projects.")
            elif selected_profile["role"] == "Developer":
                st.info("💻 You can view and update assigned tasks.")
            elif selected_profile["role"] == "Client":
                st.info("📈 You can monitor progress and reports.")
