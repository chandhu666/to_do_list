
const API = "/api/tasks";

// READ: Display all tasks
async function loadTasks() {

    const response = await fetch(API);
    const tasks = await response.json();

    const taskList = document.getElementById("taskList");

    taskList.innerHTML = "";

    tasks.forEach(task => {

        const li = document.createElement("li");

        // Task name
        const span = document.createElement("span");
        span.textContent = task.title;

        if (task.completed) {
            span.style.textDecoration = "line-through";
        }

        // Complete button
        const completeBtn = document.createElement("button");
        completeBtn.textContent = task.completed ? "Undo" : "Complete";

        completeBtn.onclick = () => toggleTask(task);

        // Edit button
        const editBtn = document.createElement("button");
        editBtn.textContent = "Edit";

        editBtn.onclick = () => updateTask(task);

        // Delete button
        const deleteBtn = document.createElement("button");
        deleteBtn.textContent = "Delete";

        deleteBtn.onclick = () => deleteTask(task.id);

        li.appendChild(span);
        li.appendChild(completeBtn);
        li.appendChild(editBtn);
        li.appendChild(deleteBtn);

        taskList.appendChild(li);

    });
}


// CREATE: Add a new task
async function addTask() {

    const input = document.getElementById("taskInput");

    const title = input.value.trim();

    if (title === "") {
        alert("Please enter a task");
        return;
    }

    await fetch(API, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ title: title })
    });

    input.value = "";

    loadTasks();
}


// UPDATE: Edit a task
async function updateTask(task) {

    const newTitle = prompt("Enter new task", task.title);

    if (newTitle === null || newTitle.trim() === "") {
        return;
    }

    await fetch(API + "/" + task.id, {
        method: "PUT",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ title: newTitle })
    });

    loadTasks();
}


// UPDATE: Complete a task
async function toggleTask(task) {

    await fetch(API + "/" + task.id, {
        method: "PATCH",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            completed: !task.completed
        })
    });

    loadTasks();
}


// DELETE: Delete a task
async function deleteTask(id) {

    if (!confirm("Are you sure you want to delete?")) {
        return;
    }

    await fetch(API + "/" + id, {
        method: "DELETE"
    });

    loadTasks();
}


// Display saved tasks when website opens
loadTasks();

