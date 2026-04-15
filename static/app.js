const taskForm = document.getElementById("taskForm");
const taskNameInput = document.getElementById("taskName");
const taskList = document.getElementById("taskList");
const messageEl = document.getElementById("message");

const totalCountEl = document.getElementById("totalCount");
const pendingCountEl = document.getElementById("pendingCount");
const completedCountEl = document.getElementById("completedCount");


function setMessage(text, type = "") {
  messageEl.textContent = text;
  messageEl.className = "message";
  if (type) {
    messageEl.classList.add(type);
  }
}


function updateStats(tasks) {
  const total = tasks.length;
  const completed = tasks.filter((task) => task.status === "Completed").length;
  const pending = total - completed;

  totalCountEl.textContent = String(total);
  pendingCountEl.textContent = String(pending);
  completedCountEl.textContent = String(completed);
}


function renderTasks(tasks) {
  updateStats(tasks);
  taskList.innerHTML = "";

  if (!tasks.length) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = "No tasks yet. Add one to get started.";
    taskList.appendChild(empty);
    return;
  }

  tasks.forEach((task, index) => {
    const card = document.createElement("article");
    card.className = "task-card";
    if (task.status === "Completed") {
      card.classList.add("completed");
    }

    const main = document.createElement("div");
    main.className = "task-main";

    const name = document.createElement("p");
    name.className = "task-name";
    name.textContent = task.name;

    const meta = document.createElement("p");
    meta.className = "task-meta";
    meta.textContent = `Status: ${task.status}`;

    main.appendChild(name);
    main.appendChild(meta);

    const actions = document.createElement("div");
    actions.className = "task-actions";

    if (task.status !== "Completed") {
      const completeBtn = document.createElement("button");
      completeBtn.className = "btn-complete";
      completeBtn.type = "button";
      completeBtn.textContent = "Complete";
      completeBtn.addEventListener("click", () => completeTask(index));
      actions.appendChild(completeBtn);
    }

    const deleteBtn = document.createElement("button");
    deleteBtn.className = "btn-delete";
    deleteBtn.type = "button";
    deleteBtn.textContent = "Delete";
    deleteBtn.addEventListener("click", () => deleteTask(index));
    actions.appendChild(deleteBtn);

    card.appendChild(main);
    card.appendChild(actions);
    taskList.appendChild(card);
  });
}


async function fetchTasks() {
  try {
    const response = await fetch("/api/tasks");
    if (!response.ok) {
      throw new Error("Unable to load tasks.");
    }

    const tasks = await response.json();
    renderTasks(tasks);
  } catch (error) {
    setMessage(error.message || "Unexpected error.", "error");
  }
}


async function addTask(name) {
  try {
    const response = await fetch("/api/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name })
    });

    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || "Unable to add task.");
    }

    renderTasks(result.tasks);
    setMessage("Task added successfully.", "ok");
  } catch (error) {
    setMessage(error.message || "Unexpected error.", "error");
  }
}


async function completeTask(index) {
  try {
    const response = await fetch(`/api/tasks/${index}/complete`, {
      method: "PATCH"
    });

    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || "Unable to complete task.");
    }

    renderTasks(result.tasks);
    setMessage("Task marked as completed.", "ok");
  } catch (error) {
    setMessage(error.message || "Unexpected error.", "error");
  }
}


async function deleteTask(index) {
  try {
    const response = await fetch(`/api/tasks/${index}`, {
      method: "DELETE"
    });

    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || "Unable to delete task.");
    }

    renderTasks(result.tasks);
    setMessage("Task deleted.", "ok");
  } catch (error) {
    setMessage(error.message || "Unexpected error.", "error");
  }
}


taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const name = taskNameInput.value.trim();

  if (!name) {
    setMessage("Task name cannot be empty.", "error");
    return;
  }

  await addTask(name);
  taskNameInput.value = "";
  taskNameInput.focus();
});


fetchTasks();
