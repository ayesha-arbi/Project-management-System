import streamlit as st
import heapq
import pandas as pd
import json
import os
from dataclasses import dataclass, field
from typing import List
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import csv
from io import BytesIO
import base64

# ===========================
# CUSTOM CSS FOR MODERN UI
# ===========================
def inject_custom_css():
    st.markdown("""
    <style>
    * {
        margin: 0;
        padding: 0;
    }
    
    body {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #e2e8f0;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 2rem 1rem;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 1rem 1.5rem;
        background: rgba(30, 41, 59, 0.5);
        border-radius: 0.75rem;
        border: 1px solid rgba(148, 163, 184, 0.2);
        color: #94a3b8;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
        color: white;
        border: 1px solid #0ea5e9;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
    }
    
    .metric-card {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(148, 163, 184, 0.2);
        padding: 1.5rem;
        border-radius: 1rem;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        border: 1px solid #3b82f6;
        background: rgba(30, 41, 59, 1);
        box-shadow: 0 4px 20px rgba(59, 130, 246, 0.2);
    }
    
    .task-card {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(148, 163, 184, 0.1);
        padding: 1.25rem;
        border-radius: 0.875rem;
        margin-bottom: 0.75rem;
        transition: all 0.3s ease;
        border-left: 4px solid transparent;
    }
    
    .task-card:hover {
        border-color: #3b82f6;
        background: rgba(30, 41, 59, 1);
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.15);
        border-left-color: #3b82f6;
    }
    
    .priority-high {
        background: rgba(239, 68, 68, 0.15);
        border: 1px solid rgba(239, 68, 68, 0.5);
        color: #fca5a5;
    }
    
    .priority-medium {
        background: rgba(251, 146, 60, 0.15);
        border: 1px solid rgba(251, 146, 60, 0.5);
        color: #fdba74;
    }
    
    .priority-low {
        background: rgba(34, 197, 94, 0.15);
        border: 1px solid rgba(34, 197, 94, 0.5);
        color: #86efac;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 0.75rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
    }
    
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select {
        background: rgba(30, 41, 59, 0.9) !important;
        border: 1px solid rgba(148, 163, 184, 0.3) !important;
        color: #e2e8f0 !important;
        border-radius: 0.75rem !important;
        padding: 0.75rem !important;
    }
    
    .stSelectbox > div > div > select:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
    }
    
    .header-gradient {
        background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .ai-insight {
        background: rgba(168, 85, 247, 0.15);
        border-left: 4px solid #a855f7;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        color: #d8b4fe;
    }
    
    .success-badge {
        background: rgba(34, 197, 94, 0.2);
        color: #86efac;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: 600;
    }
    
    .pending-badge {
        background: rgba(59, 130, 246, 0.2);
        color: #93c5fd;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)

# ===========================
# BACKEND: DATA PERSISTENCE
# ===========================
class DataManager:
    def __init__(self):
        self.data_folder = "project_data"
        self.projects_file = f"{self.data_folder}/projects.json"
        self.tasks_file = f"{self.data_folder}/tasks.csv"
        self.members_file = f"{self.data_folder}/members.csv"
        self.chat_file = f"{self.data_folder}/chat.csv"
        self.activities_file = f"{self.data_folder}/activities.csv"
        self._ensure_data_folder()

    def _ensure_data_folder(self):
        if not os.path.exists(self.data_folder):
            os.makedirs(self.data_folder)

    def save_projects(self, projects_list):
        data = []
        for project in projects_list:
            data.append({
                'name': project.name,
                'description': project.description,
                'created_at': project.created_at,
                'task_counter': project.task_counter
            })
        with open(self.projects_file, 'w') as f:
            json.dump(data, f, indent=4)

    def load_projects(self):
        if os.path.exists(self.projects_file):
            with open(self.projects_file, 'r') as f:
                return json.load(f)
        return []

    def save_tasks(self, all_tasks):
        if all_tasks:
            df = pd.DataFrame(all_tasks)
            df.to_csv(self.tasks_file, index=False)

    def load_tasks(self):
        if os.path.exists(self.tasks_file):
            df = pd.read_csv(self.tasks_file)
            return df.to_dict('records')
        return []

    def save_members(self, all_members):
        if all_members:
            df = pd.DataFrame(all_members)
            df.to_csv(self.members_file, index=False)

    def load_members(self):
        if os.path.exists(self.members_file):
            df = pd.read_csv(self.members_file)
            return df.to_dict('records')
        return []

    def save_chat(self, all_messages):
        if all_messages:
            df = pd.DataFrame(all_messages)
            df.to_csv(self.chat_file, index=False)

    def load_chat(self):
        if os.path.exists(self.chat_file):
            df = pd.read_csv(self.chat_file)
            return df.to_dict('records')
        return []

    def save_activities(self, all_activities):
        if all_activities:
            df = pd.DataFrame(all_activities)
            df.to_csv(self.activities_file, index=False)

    def load_activities(self):
        if os.path.exists(self.activities_file):
            df = pd.read_csv(self.activities_file)
            return df.to_dict('records')
        return []

    def export_project_report(self, project):
        """Export comprehensive project report"""
        report_data = []
        
        # Project summary
        summary = {
            'Project Name': project.name,
            'Description': project.description,
            'Created': project.created_at,
            'Total Tasks': len(project.all_tasks),
            'Completed': sum(1 for t in project.all_tasks if t.completed),
            'Pending': sum(1 for t in project.all_tasks if not t.completed),
            'Progress': f"{project.get_progress():.1f}%",
            'Team Size': len(project.team_members.get_all())
        }
        
        # Create DataFrames
        summary_df = pd.DataFrame([summary])
        
        tasks_data = []
        for task in project.all_tasks:
            tasks_data.append({
                'Task ID': task.task_id,
                'Task Name': task.task_name,
                'Assigned To': task.assigned_to,
                'Priority': task.priority,
                'Status': 'Completed' if task.completed else 'Pending',
                'Created At': task.created_at
            })
        tasks_df = pd.DataFrame(tasks_data)
        
        # Create Excel file with multiple sheets
        filename = f"{self.data_folder}/{project.name}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            tasks_df.to_excel(writer, sheet_name='Tasks', index=False)
        
        return filename

    def import_tasks_from_csv(self, uploaded_file):
        try:
            df = pd.read_csv(uploaded_file)
            required_columns = ['task_name', 'assigned_to', 'priority']
            if all(col in df.columns for col in required_columns):
                return df.to_dict('records')
            return None
        except Exception as e:
            st.error(f"Error importing CSV: {e}")
            return None

# ===========================
# DATA STRUCTURES
# ===========================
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

    def get_all(self):
        items = []
        current = self.head
        while current:
            items.append(current.data)
            current = current.next
        return items

@dataclass(order=True)
class Task:
    priority_value: int
    task_name: str = field(compare=False)
    assigned_to: str = field(compare=False)
    priority: str = field(compare=False)
    completed: bool = field(default=False, compare=False)
    task_id: int = field(default=0, compare=False)
    created_at: str = field(default="", compare=False)

class TeamMember:
    def __init__(self, name, role="Team Member", email=""):
        self.name = name
        self.role = role
        self.email = email
        self.activity_stack = []

    def add_activity(self, activity):
        self.activity_stack.append({
            "action": activity,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    def get_recent_activities(self, count=5):
        return self.activity_stack[-count:][::-1] if self.activity_stack else []

class ChatMessage:
    def __init__(self, sender, message, timestamp):
        self.sender = sender
        self.message = message
        self.timestamp = timestamp

class ChatQueue:
    def __init__(self):
        self.messages = []

    def add_message(self, sender, message):
        msg = ChatMessage(sender, message, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.messages.append(msg)

    def get_all_messages(self):
        return self.messages

class Project:
    def __init__(self, name, description=""):
        self.name = name
        self.description = description
        self.tasks_heap: List[Task] = []
        self.all_tasks: List[Task] = []
        self.task_counter = 0
        self.team_members = LinkedList()
        self.chat = ChatQueue()
        self.created_at = datetime.now().strftime("%Y-%m-%d")

    def add_task(self, task_name, assigned_to, priority):
        priority_map = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
        p_val = -priority_map.get(priority, 1)
        self.task_counter += 1
        task = Task(
            p_val,
            task_name,
            assigned_to,
            priority,
            task_id=self.task_counter,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M")
        )
        self.all_tasks.append(task)
        heapq.heappush(self.tasks_heap, task)
        members = self.team_members.get_all()
        for member in members:
            if member.name == assigned_to:
                member.add_activity(f"Assigned task: {task_name}")

    def complete_task(self, task_id):
        for task in self.all_tasks:
            if int(task.task_id) == int(task_id):
                task.completed = True
                members = self.team_members.get_all()
                for member in members:
                    if member.name == task.assigned_to:
                        member.add_activity(f"Completed task: {task.task_name}")
                return True
        return False

    def remove_task(self, task_id):
        removed = False
        for i, task in enumerate(self.all_tasks):
            if int(task.task_id) == int(task_id):
                self.all_tasks.pop(i)
                removed = True
                break
        self.tasks_heap = []
        for t in self.all_tasks:
            heapq.heappush(self.tasks_heap, t)
        return removed

    def get_progress(self):
        if not self.all_tasks:
            return 0
        completed = sum(1 for task in self.all_tasks if task.completed)
        return (completed / len(self.all_tasks)) * 100

    def add_team_member(self, name, role="Team Member", email=""):
        self.team_members.add(TeamMember(name, role, email))

    def remove_team_member(self, index):
        self.team_members.remove(index)

    def get_task_stats(self):
        total = len(self.all_tasks)
        completed = sum(1 for t in self.all_tasks if t.completed)
        high = sum(1 for t in self.all_tasks if t.priority == "HIGH" and not t.completed)
        medium = sum(1 for t in self.all_tasks if t.priority == "MEDIUM" and not t.completed)
        low = sum(1 for t in self.all_tasks if t.priority == "LOW" and not t.completed)
        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "high": high,
            "medium": medium,
            "low": low
        }

# ===========================
# UNIQUE AI FEATURE: Smart Task Recommendations
# ===========================
def generate_ai_recommendations(project):
    """AI-powered recommendations based on project analytics"""
    recommendations = []
    tasks = project.all_tasks
    members = project.team_members.get_all()
    
    if not tasks or not members:
        return []
    
    # 1. Workload Balancing
    workload = {}
    for member in members:
        pending = sum(1 for t in tasks if t.assigned_to == member.name and not t.completed)
        workload[member.name] = pending
    
    max_workload = max(workload.values()) if workload else 0
    min_workload = min(workload.values()) if workload else 0
    
    if max_workload > min_workload + 3:
        overloaded = max(workload, key=workload.get)
        underutilized = min(workload, key=workload.get)
        recommendations.append({
            "type": "balance",
            "icon": "⚖️",
            "title": "Workload Imbalance Detected",
            "message": f"{overloaded} has {workload[overloaded]} tasks vs {underutilized} with {workload[underutilized]}. Consider rebalancing work.",
            "severity": "warning"
        })
    
    # 2. High Priority Alert
    pending_high = sum(1 for t in tasks if t.priority == "HIGH" and not t.completed)
    if pending_high > 3:
        recommendations.append({
            "type": "urgency",
            "icon": "🚨",
            "title": "High Priority Backlog",
            "message": f"{pending_high} high-priority tasks pending. Recommend prioritizing these immediately.",
            "severity": "critical"
        })
    
    # 3. Completion Rate Milestone
    if tasks:
        completion_rate = (sum(1 for t in tasks if t.completed) / len(tasks)) * 100
        if completion_rate >= 75:
            recommendations.append({
                "type": "success",
                "icon": "🎉",
                "title": "Great Progress!",
                "message": f"Project is {completion_rate:.0f}% complete. Keep up the momentum!",
                "severity": "success"
            })
        elif completion_rate >= 50:
            recommendations.append({
                "type": "milestone",
                "icon": "📈",
                "title": "Halfway There",
                "message": f"Project is {completion_rate:.0f}% complete. Maintain current pace.",
                "severity": "info"
            })
    
    # 4. Team Utilization
    idle_members = [m for m in members if workload[m.name] == 0]
    unassigned_tasks = sum(1 for t in tasks if t.assigned_to == "Unassigned" and not t.completed)
    if idle_members and unassigned_tasks > 0:
        recommendations.append({
            "type": "optimize",
            "icon": "✨",
            "title": "Optimize Resource Allocation",
            "message": f"{len(idle_members)} team member(s) available. {unassigned_tasks} task(s) need assignment.",
            "severity": "info"
        })
    
    # 5. Task Age Alert
    old_tasks = [t for t in tasks if not t.completed and t.priority == "HIGH"]
    if old_tasks:
        recommendations.append({
            "type": "age",
            "icon": "⏳",
            "title": "Old High-Priority Tasks",
            "message": f"Some high-priority tasks are pending. Review and expedite completion.",
            "severity": "warning"
        })
    
    return recommendations if recommendations else [{
        "type": "success",
        "icon": "✅",
        "title": "Project Healthy",
        "message": "Everything looks good! Project is running smoothly.",
        "severity": "success"
    }]

# ===========================
# HELPER FUNCTIONS
# ===========================
def save_all_data(projects, data_manager):
    projects_list = projects.get_all()
    data_manager.save_projects(projects_list)
    
    all_tasks = []
    for project in projects_list:
        for task in project.all_tasks:
            all_tasks.append({
                'project_name': project.name,
                'task_id': task.task_id,
                'task_name': task.task_name,
                'assigned_to': task.assigned_to,
                'priority': task.priority,
                'completed': task.completed,
                'created_at': task.created_at
            })
    data_manager.save_tasks(all_tasks)
    
    all_members = []
    for project in projects_list:
        for member in project.team_members.get_all():
            all_members.append({
                'project_name': project.name,
                'name': member.name,
                'role': member.role,
                'email': member.email
            })
    data_manager.save_members(all_members)
    
    all_messages = []
    for project in projects_list:
        for msg in project.chat.get_all_messages():
            all_messages.append({
                'project_name': project.name,
                'sender': msg.sender,
                'message': msg.message,
                'timestamp': msg.timestamp
            })
    data_manager.save_chat(all_messages)
    
    all_activities = []
    for project in projects_list:
        for member in project.team_members.get_all():
            for activity in member.activity_stack:
                all_activities.append({
                    'project_name': project.name,
                    'member_name': member.name,
                    'action': activity['action'],
                    'timestamp': activity['timestamp']
                })
    data_manager.save_activities(all_activities)

def load_all_data(data_manager):
    projects = LinkedList()
    projects_data = data_manager.load_projects()
    tasks_data = data_manager.load_tasks()
    members_data = data_manager.load_members()
    chat_data = data_manager.load_chat()
    activities_data = data_manager.load_activities()

    for proj_data in projects_data:
        project = Project(proj_data['name'], proj_data.get('description', ''))
        project.created_at = proj_data.get('created_at', project.created_at)
        project.task_counter = int(proj_data.get('task_counter', 0))
        
        for member_data in members_data:
            if member_data['project_name'] == project.name:
                project.add_team_member(
                    member_data['name'], 
                    member_data.get('role', 'Team Member'), 
                    member_data.get('email', '')
                )
        
        for activity_data in activities_data:
            if activity_data['project_name'] == project.name:
                members = project.team_members.get_all()
                for member in members:
                    if member.name == activity_data['member_name']:
                        member.activity_stack.append({
                            'action': activity_data['action'],
                            'timestamp': activity_data['timestamp']
                        })
        
        for task_data in tasks_data:
            if task_data['project_name'] == project.name:
                project.add_task(
                    task_data['task_name'],
                    task_data['assigned_to'],
                    task_data['priority']
                )
                try:
                    last_task = project.all_tasks[-1]
                    completed_raw = task_data.get('completed', False)
                    if isinstance(completed_raw, str):
                        completed = completed_raw.lower() in ['true', '1', 'yes']
                    else:
                        completed = bool(completed_raw)
                    last_task.completed = completed
                    last_task.task_id = int(task_data.get('task_id', last_task.task_id))
                except Exception:
                    pass
        
        for chat_msg in chat_data:
            if chat_msg['project_name'] == project.name:
                project.chat.add_message(chat_msg['sender'], chat_msg['message'])
        
        projects.add(project)
    return projects

def create_analytics_charts(project):
    """Create professional analytics visualizations"""
    stats = project.get_task_stats()
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        specs=[
            [{"type": "pie"}, {"type": "bar"}],
            [{"type": "scatter"}, {"type": "indicator"}]
        ],
        subplot_titles=("Task Completion", "Priority Distribution", "Member Workload", "Progress")
    )
    
    # Pie chart
    fig.add_trace(
        go.Pie(
            labels=['Completed', 'Pending'],
            values=[stats['completed'], stats['pending']],
            marker=dict(colors=['#22c55e', '#3b82f6']),
            hole=0.4
        ),
        row=1, col=1
    )
    
    # Bar chart
    fig.add_trace(
        go.Bar(
            x=['High', 'Medium', 'Low'],
            y=[stats['high'], stats['medium'], stats['low']],
            marker=dict(color=['#ef4444', '#f97316', '#22c55e']),
            text=[stats['high'], stats['medium'], stats['low']],
            textposition='auto'
        ),
        row=1, col=2
    )
    
    # Member workload
    members = project.team_members.get_all()
    member_names = [m.name for m in members]
    member_tasks = [sum(1 for t in project.all_tasks if t.assigned_to == m.name and not t.completed) for m in members]
    
    if member_names:
        fig.add_trace(
            go.Scatter(
                x=member_names,
                y=member_tasks,
                mode='lines+markers',
                name='Pending Tasks',
                line=dict(color='#3b82f6', width=2),
                marker=dict(size=8)
            ),
            row=2, col=1
        )
    
    # Progress indicator
    progress = project.get_progress()
    fig.add_trace(
        go.Indicator(
            mode="gauge+number+delta",
            value=progress,
            domain={'x': [0, 1], 'y': [0, 1]},
            gauge=dict(
                axis=dict(range=[0, 100]),
                bar=dict(color="#3b82f6"),
                steps=[
                    {'range': [0, 50], 'color': "#1e293b"},
                    {'range': [50, 100], 'color': "#0f172a"}
                ]
            ),
            title="Progress %"
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        showlegend=False,
        height=700,
        template="plotly_dark",
        paper_bgcolor='rgba(15, 23, 42, 0)',
        plot_bgcolor='rgba(15, 23, 42, 0)',
        font=dict(color='#e2e8f0')
    )
    
    return fig

# ===========================
# STREAMLIT UI SETUP
# ===========================
inject_custom_css()

st.set_page_config(
    page_title="ProManage - Advanced Project Management",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "data_manager" not in st.session_state:
    st.session_state.data_manager = DataManager()
data_manager = st.session_state.data_manager

if "projects" not in st.session_state:
    st.session_state.projects = load_all_data(data_manager)
if "auto_save" not in st.session_state:
    st.session_state.auto_save = True
if "selected_project_idx" not in st.session_state:
    st.session_state.selected_project_idx = 0

projects = st.session_state.projects.get_all()

# Auto-save
if st.session_state.auto_save and projects:
    save_all_data(st.session_state.projects, data_manager)

# Header
st.markdown("---")
col1, col2 = st.columns([0.3, 0.7])
with col1:
    st.markdown("# 🚀 **ProManage**")
with col2:
    st.markdown("### *Advanced Project Management with AI Intelligence*")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.session_state.auto_save = st.checkbox("✅ Auto-save", value=st.session_state.auto_save)
    
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        if st.button("💾 Save Now"):
            save_all_data(st.session_state.projects, data_manager)
            st.success("✅ Saved!")
    with col_s2:
        if st.button("🔄 Reload"):
            st.session_state.projects = load_all_data(data_manager)
            st.success("✅ Reloaded!")
    
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    if projects:
        col_stat1, col_stat2 = st.columns(2)
        with col_stat1:
            st.metric("📁 Projects", len(projects))
            st.metric("👥 Team Members", sum(len(p.team_members.get_all()) for p in projects))
        with col_stat2:
            st.metric("📋 Total Tasks", sum(len(p.all_tasks) for p in projects))
            completed = sum(sum(1 for t in p.all_tasks if t.completed) for p in projects)
            st.metric("✅ Completed", completed)
    else:
        st.info("📭 No data yet")

# Main Navigation
tab_home, tab_tasks, tab_team, tab_chat, tab_analytics, tab_data = st.tabs(
    ["🏠 Home", "📋 Tasks", "👥 Team", "💬 Chat", "📈 Analytics", "💾 Data"]
)

# ===========================
# HOME TAB
# ===========================
with tab_home:
    st.markdown("## 📂 Projects Dashboard")
    
    col_new1, col_new2 = st.columns([0.7, 0.3])
    
    with col_new1:
        st.markdown("### ➕ Create New Project")
        col_input1, col_input2, col_btn = st.columns([1, 1, 0.3])
        with col_input1:
            new_proj_name = st.text_input("Project Name", placeholder="e.g., Website Redesign", key="new_proj_name")
        with col_input2:
            new_proj_desc = st.text_input("Description", placeholder="Brief description", key="new_proj_desc")
        with col_btn:
            st.write("")
            if st.button("🚀 Create", key="create_proj_btn"):
                if new_proj_name.strip():
                    st.session_state.projects.add(Project(new_proj_name, new_proj_desc))
                    save_all_data(st.session_state.projects, data_manager)
                    st.success(f"✅ Project '{new_proj_name}' created!")
                    st.rerun()
                else:
                    st.error("❌ Please enter a project name")
    
    st.markdown("---")
    
    if projects:
        for idx, proj in enumerate(projects):
            completed = sum(1 for t in proj.all_tasks if t.completed)
            total = len(proj.all_tasks)
            progress = (completed / total * 100) if total > 0 else 0
            stats = proj.get_task_stats()
            
            with st.container():
                col_card1, col_card2, col_card3 = st.columns([0.7, 0.15, 0.15])
                
                with col_card1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <h3 style="color: #60a5fa; margin: 0;">{proj.name}</h3>
                        <p style="color: #94a3b8; margin: 5px 0; font-size: 0.9rem;">{proj.description or 'No description'}</p>
                        <div style="display: flex; gap: 2rem; margin: 1rem 0; font-size: 0.9rem;">
                            <span>📊 {total} tasks</span>
                            <span>✅ {completed} completed</span>
                            <span>👥 {len(proj.team_members.get_all())} members</span>
                            <span>📅 {proj.created_at}</span>
                        </div>
                        <div style="background: #0f172a; height: 8px; border-radius: 4px; overflow: hidden;">
                            <div style="background: linear-gradient(90deg, #3b82f6, #06b6d4); height: 100%; width: {progress}%;"></div>
                        </div>
                        <p style="color: #60a5fa; margin: 8px 0 0 0; font-weight: 600;">{progress:.1f}% Complete</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col_card2:
                    if st.button("📊 View", key=f"view_proj_{idx}"):
                        st.session_state.selected_project_idx = idx
                        st.rerun()
                
                with col_card3:
                    if st.button("🗑️ Delete", key=f"del_proj_{idx}"):
                        st.session_state.projects.remove(idx)
                        save_all_data(st.session_state.projects, data_manager)
                        st.rerun()
    else:
        st.info("🎯 No projects yet. Create your first project above!")

# ===========================
# TASKS TAB
# ===========================
with tab_tasks:
    if not projects:
        st.warning("⚠️ Create a project first!")
    else:
        st.markdown("## 📋 Task Management")
        
        col_proj1, col_proj2 = st.columns([0.7, 0.3])
        with col_proj1:
            proj_names = [p.name for p in projects]
            selected_proj_name = st.selectbox("Select Project", proj_names, key="task_proj_select")
            proj_idx = proj_names.index(selected_proj_name)
            project = projects[proj_idx]
        
        with col_proj2:
            if st.button("🤖 AI Insights", key="ai_insights_btn"):
                st.session_state.show_ai_insights = not st.session_state.get("show_ai_insights", False)
        
        # AI Recommendations
        if st.session_state.get("show_ai_insights", False):
            st.markdown("### 🧠 Smart Recommendations")
            recommendations = generate_ai_recommendations(project)
            
            for rec in recommendations:
                severity_color = {
                    "critical": "#ef4444",
                    "warning": "#f97316",
                    "info": "#3b82f6",
                    "success": "#22c55e"
                }.get(rec.get("severity", "info"), "#3b82f6")
                
                st.markdown(f"""
                <div class="ai-insight" style="border-left-color: {severity_color}; background: rgba({severity_color[1:3]}, {severity_color[3:5]}, {severity_color[5:7]}, 0.1);">
                    <b>{rec['icon']} {rec['title']}</b><br>
                    {rec['message']}
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Create Task
        st.markdown("### ➕ New Task")
        members = project.team_members.get_all()
        
        if not members:
            st.warning("⚠️ Add team members first in the Team tab!")
        else:
            col_t1, col_t2, col_t3, col_t4 = st.columns([0.4, 0.3, 0.2, 0.1])
            with col_t1:
                task_name = st.text_input("Task Name", placeholder="Enter task name", key="new_task_name")
            with col_t2:
                assigned_to = st.selectbox("Assign To", [m.name for m in members], key="task_assign")
            with col_t3:
                priority = st.selectbox("Priority", ["HIGH", "MEDIUM", "LOW"], key="task_priority")
            with col_t4:
                st.write("")
                if st.button("Add", key="add_task_btn"):
                    if task_name.strip():
                        project.add_task(task_name, assigned_to, priority)
                        save_all_data(st.session_state.projects, data_manager)
                        st.success("✅ Task added!")
                        st.rerun()
        
        st.markdown("---")
        
        # Task Filters
        col_filter1, col_filter2 = st.columns(2)
        with col_filter1:
            status_filter = st.selectbox("Filter by Status", ["All", "Pending", "Completed"], key="status_filter")
        with col_filter2:
            priority_filter = st.selectbox("Filter by Priority", ["All", "HIGH", "MEDIUM", "LOW"], key="priority_filter")
        
        # Filter tasks
        filtered_tasks = project.all_tasks
        if status_filter == "Completed":
            filtered_tasks = [t for t in filtered_tasks if t.completed]
        elif status_filter == "Pending":
            filtered_tasks = [t for t in filtered_tasks if not t.completed]
        
        if priority_filter != "All":
            filtered_tasks = [t for t in filtered_tasks if t.priority == priority_filter]
        
        # Display tasks
        st.markdown("### 📝 Tasks")
        if filtered_tasks:
            for task in filtered_tasks:
                priority_class = {
                    "HIGH": "priority-high",
                    "MEDIUM": "priority-medium",
                    "LOW": "priority-low"
                }.get(task.priority, "priority-low")
                
                col_check, col_task, col_actions = st.columns([0.05, 0.85, 0.1])
                
                with col_check:
                    if st.checkbox("", value=task.completed, key=f"complete_task_{task.task_id}"):
                        project.complete_task(task.task_id)
                        save_all_data(st.session_state.projects, data_manager)
                        st.rerun()
                
                with col_task:
                    status_badge = '<span class="success-badge">✅ Done</span>' if task.completed else '<span class="pending-badge">⏳ Pending</span>'
                    st.markdown(f"""
                    <div class="task-card" style="opacity: {'0.6' if task.completed else '1'};">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <span style="font-size: 1.1rem; font-weight: 600; {'text-decoration: line-through; color: #64748b;' if task.completed else 'color: #e2e8f0;'}">{task.task_name}</span>
                                <span style="margin-left: 1rem; color: #94a3b8;">ID: #{task.task_id}</span>
                            </div>
                            {status_badge}
                        </div>
                        <div style="margin-top: 0.5rem; display: flex; gap: 1rem; font-size: 0.9rem; color: #94a3b8;">
                            <span>👤 {task.assigned_to}</span>
                            <span class="{priority_class}" style="padding: 0.25rem 0.5rem; border-radius: 0.25rem;">⚡ {task.priority}</span>
                            <span>📅 {task.created_at}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col_actions:
                    if st.button("🗑️", key=f"del_task_{task.task_id}", help="Delete task"):
                        project.remove_task(task.task_id)
                        save_all_data(st.session_state.projects, data_manager)
                        st.rerun()
        else:
            st.info("No tasks found with current filters")

# ===========================
# TEAM TAB
# ===========================
with tab_team:
    if not projects:
        st.warning("⚠️ Create a project first!")
    else:
        st.markdown("## 👥 Team Management")
        
        proj_names = [p.name for p in projects]
        selected_proj_name = st.selectbox("Select Project", proj_names, key="team_proj_select")
        proj_idx = proj_names.index(selected_proj_name)
        project = projects[proj_idx]
        
        st.markdown("---")
        st.markdown("### ➕ Add Team Member")
        
        col_tm1, col_tm2, col_tm3, col_tm4 = st.columns([0.35, 0.25, 0.3, 0.1])
        with col_tm1:
            member_name = st.text_input("Member Name", placeholder="Full name", key="new_member_name")
        with col_tm2:
            member_role = st.selectbox("Role", ["Developer", "Designer", "Manager", "Team Lead"], key="member_role")
        with col_tm3:
            member_email = st.text_input("Email", placeholder="email@example.com", key="member_email")
        with col_tm4:
            st.write("")
            if st.button("Add", key="add_member_btn"):
                if member_name.strip():
                    project.add_team_member(member_name, member_role, member_email)
                    save_all_data(st.session_state.projects, data_manager)
                    st.success("✅ Member added!")
                    st.rerun()
                else:
                    st.error("❌ Please enter a name")
        
        st.markdown("---")
        st.markdown("### 👨‍💼 Team Members")
        
        members = project.team_members.get_all()
        if members:
            for idx, member in enumerate(members):
                pending_tasks = sum(1 for t in project.all_tasks if t.assigned_to == member.name and not t.completed)
                completed_tasks = sum(1 for t in project.all_tasks if t.assigned_to == member.name and t.completed)
                
                with st.expander(f"👤 {member.name} • {member.role}", expanded=False):
                    col_mem1, col_mem2, col_mem3 = st.columns(3)
                    
                    with col_mem1:
                        st.metric("📧 Email", member.email or "N/A")
                    with col_mem2:
                        st.metric("⏳ Pending", pending_tasks)
                    with col_mem3:
                        st.metric("✅ Completed", completed_tasks)
                    
                    if member.get_recent_activities():
                        st.markdown("#### 📋 Recent Activities")
                        for act in member.get_recent_activities(5):
                            st.caption(f"🔹 {act['action']}")
                            st.caption(f"⏰ {act['timestamp']}")
                    
                    col_del, col_empty = st.columns([0.2, 0.8])
                    with col_del:
                        if st.button("🗑️ Remove", key=f"del_member_{idx}"):
                            project.remove_team_member(idx)
                            save_all_data(st.session_state.projects, data_manager)
                            st.rerun()
        else:
            st.info("No team members yet")

# ===========================
# CHAT TAB
# ===========================
with tab_chat:
    if not projects:
        st.warning("⚠️ Create a project first!")
    else:
        st.markdown("## 💬 Project Chat")
        
        proj_names = [p.name for p in projects]
        selected_proj_name = st.selectbox("Select Project", proj_names, key="chat_proj_select")
        proj_idx = proj_names.index(selected_proj_name)
        project = projects[proj_idx]
        
        members = project.team_members.get_all()
        
        if not members:
            st.warning("⚠️ Add team members first!")
        else:
            st.markdown("---")
            
            # Display chat
            st.markdown(f"### Chat History - {project.name}")
            
            messages = project.chat.get_all_messages()
            if messages:
                for msg in messages[-50:]:
                    st.markdown(f"""
                    <div style="background: rgba(30, 41, 59, 0.8); padding: 1rem; border-radius: 0.75rem; margin-bottom: 0.5rem; border-left: 3px solid #3b82f6;">
                        <b style="color: #60a5fa;">{msg.sender}</b> <span style="color: #64748b; font-size: 0.85rem;">@ {msg.timestamp}</span>
                        <p style="margin: 0.5rem 0 0 0; color: #e2e8f0;">{msg.message}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No messages yet. Start a conversation!")
            
            st.markdown("---")
            st.markdown("### ✍️ Send Message")
            
            col_sender, col_msg = st.columns([0.25, 0.75])
            
            with col_sender:
                sender = st.selectbox("Your Name", [m.name for m in members], key="chat_sender")
            
            with col_msg:
                message = st.text_area("Message", placeholder="Type your message...", key="chat_message", height=80)
            
            if st.button("📤 Send", key="send_msg_btn"):
                if message.strip():
                    project.chat.add_message(sender, message)
                    for member in members:
                        if member.name == sender:
                            member.add_activity(f"Sent message: {message[:50]}")
                    save_all_data(st.session_state.projects, data_manager)
                    st.success("✅ Message sent!")
                    st.rerun()
                else:
                    st.error("❌ Message cannot be empty")

# ===========================
# ANALYTICS TAB
# ===========================
with tab_analytics:
    if not projects:
        st.warning("⚠️ Create a project first!")
    else:
        st.markdown("## 📈 Project Analytics")
        
        proj_names = [p.name for p in projects]
        selected_proj_name = st.selectbox("Select Project", proj_names, key="analytics_proj_select")
        proj_idx = proj_names.index(selected_proj_name)
        project = projects[proj_idx]
        
        st.markdown("---")
        
        # Key Metrics
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        
        stats = project.get_task_stats()
        with col_m1:
            st.metric("📊 Total Tasks", stats['total'])
        with col_m2:
            st.metric("✅ Completed", stats['completed'])
        with col_m3:
            st.metric("⏳ Pending", stats['pending'])
        with col_m4:
            progress = project.get_progress()
            st.metric("📈 Progress", f"{progress:.1f}%")
        
        st.markdown("---")
        
        # Charts
        fig = create_analytics_charts(project)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.markdown("### 📋 Task Breakdown")
        
        col_a1, col_a2, col_a3 = st.columns(3)
        with col_a1:
            st.info(f"🔴 High Priority: {stats['high']}")
        with col_a2:
            st.warning(f"🟠 Medium Priority: {stats['medium']}")
        with col_a3:
            st.success(f"🟢 Low Priority: {stats['low']}")

# ===========================
# DATA TAB
# ===========================
with tab_data:
    st.markdown("## 💾 Data Management")
    
    col_d1, col_d2 = st.columns([0.5, 0.5])
    
    with col_d1:
        st.markdown("### 📥 Export Report")
        if projects:
            proj_names = [p.name for p in projects]
            export_proj_name = st.selectbox("Select Project to Export", proj_names, key="export_proj_select")
            export_proj_idx = proj_names.index(export_proj_name)
            export_project = projects[export_proj_idx]
            
            if st.button("📊 Download Excel Report", key="export_report_btn"):
                try:
                    filename = data_manager.export_project_report(export_project)
                    with open(filename, 'rb') as f:
                        st.download_button(
                            label="⬇️ Click to Download",
                            data=f,
                            file_name=filename.split('/')[-1],
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                    st.success("✅ Report ready for download!")
                except Exception as e:
                    st.error(f"❌ Error: {e}")
    
    with col_d2:
        st.markdown("### 📤 Import Tasks")
        uploaded_file = st.file_uploader("Upload CSV (task_name, assigned_to, priority)", type=['csv'], key="import_csv")
        
        if uploaded_file:
            imported_tasks = data_manager.import_tasks_from_csv(uploaded_file)
            
            if imported_tasks:
                if projects:
                    target_proj_name = st.selectbox("Import to Project", proj_names, key="import_target_proj")
                    target_proj_idx = proj_names.index(target_proj_name)
                    target_project = projects[target_proj_idx]
                    
                    if st.button("✅ Import Tasks", key="import_tasks_btn"):
                        for row in imported_tasks:
                            task_name = row.get('task_name', 'Untitled')
                            assigned_to = row.get('assigned_to', 'Unassigned')
                            priority = row.get('priority', 'LOW')
                            target_project.add_task(task_name, assigned_to, priority)
                        
                        save_all_data(st.session_state.projects, data_manager)
                        st.success(f"✅ Imported {len(imported_tasks)} tasks!")
                        st.rerun()
            else:
                st.error("❌ CSV must have columns: task_name, assigned_to, priority")
    
    st.markdown("---")
    st.markdown("### 📁 Data Files")
    
    if os.path.exists(data_manager.data_folder):
        files = os.listdir(data_manager.data_folder)
        if files:
            for file in files:
                st.caption(f"📄 {file}")
        else:
            st.info("No data files yet")
    else:
        st.info("Data folder not created yet")

# Final save
if st.session_state.auto_save and projects:
    save_all_data(st.session_state.projects, data_manager)