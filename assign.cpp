#include <iostream>
#include <vector>
#include <queue>
#include <string>
using namespace std;

enum Priority { HIGH = 3, MEDIUM = 2, LOW = 1 };

struct Task {
    string taskName;
    string assignedTo;
    Priority priority;
    bool completed;

    Task(string name, string member, Priority p) {
        taskName = name;
        assignedTo = member;
        priority = p;
        completed = false;
    }
};

// Comparator for Priority Queue → Higher priority first
struct ComparePriority {
    bool operator()(Task const& t1, Task const& t2) {
        return t1.priority < t2.priority;
    }
};

class Project {
private:
    string projectName;

public:
    vector<Task> allTasks;
    priority_queue<Task, vector<Task>, ComparePriority> urgentTasks;

    Project(string name) {
        projectName = name;
    }

    void addTask(string tName, string member, Priority p) {
        Task t(tName, member, p);
        allTasks.push_back(t);
        urgentTasks.push(t);
        cout << " Task Added Successfully: " << tName << endl;
    }

    void showAllTasks() {
        if (allTasks.empty()) {
            cout << "\n No tasks available.\n";
            return;
        }

        cout << "\n Tasks for Project: " << projectName << "\n";
        for (auto &t : allTasks) {
            cout << "- " << t.taskName
                 << " | Assigned: " << t.assignedTo
                 << " | Priority: " << t.priority
                 << " | Status: " << (t.completed ? "Completed ✅" : "Pending") 
                 << endl;
        }
    }

    void showTopPriorityTask() {
        if (urgentTasks.empty()) {
            cout << " No urgent tasks available.\n";
            return;
        }

        Task t = urgentTasks.top();
        cout << "\n Most Urgent Task:\n";
        cout << t.taskName << " → (" 
             << (t.priority == HIGH ? "HIGH" :
                 t.priority == MEDIUM ? "MEDIUM" : "LOW")
             << " Priority)\n";
    }

    void markTaskCompleted(string taskName) {
        bool found = false;
        for (auto &t : allTasks) {
            if (t.taskName == taskName) {
                t.completed = true;
                found = true;
                cout << "Task Completed: " << taskName << endl;
                break;
            }
        }
        if (!found) {
            cout << "Task not found!\n";
        }
    }
};


int main() {
    Project p("AI System");

    p.addTask("Prepare Dataset", "Maria", HIGH);
    p.addTask("Design UI", "Fatima", MEDIUM);
    p.addTask("Train Model", "Zia", HIGH);

    p.showAllTasks();
    p.showTopPriorityTask();

    p.markTaskCompleted("Design UI");
    p.showAllTasks();

    return 0;
}
