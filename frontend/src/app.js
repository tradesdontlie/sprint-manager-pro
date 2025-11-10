// Main Application Logic for Sprint Manager Pro

let currentView = 'dashboard';
let currentSprint = null;
let projects = [];
let sprints = [];
let tasks = [];

// Initialize app
document.addEventListener('DOMContentLoaded', async () => {
    await loadInitialData();
    showView('dashboard');
});

// Load initial data
async function loadInitialData() {
    try {
        projects = await projectsAPI.list();
        sprints = await sprintsAPI.list();
        tasks = await tasksAPI.list();

        try {
            currentSprint = await sprintsAPI.getCurrent();
        } catch (e) {
            console.log('No active sprint');
        }
    } catch (error) {
        showToast('Error loading data: ' + error.message, 'error');
    }
}

// View Management
function showView(viewName) {
    // Hide all views
    document.querySelectorAll('.view-container').forEach(view => {
        view.classList.add('hidden');
    });

    // Show selected view
    const view = document.getElementById(`${viewName}-view`);
    if (view) {
        view.classList.remove('hidden');
        currentView = viewName;

        // Load view-specific data
        switch(viewName) {
            case 'dashboard':
                loadDashboard();
                break;
            case 'kanban':
                loadKanban();
                break;
            case 'sprints':
                loadSprints();
                break;
            case 'projects':
                loadProjects();
                break;
            case 'analytics':
                loadAnalytics();
                break;
        }
    }
}

// Dashboard View
async function loadDashboard() {
    try {
        const stats = await analyticsAPI.overall();

        document.getElementById('total-tasks').textContent = stats.total_tasks;
        document.getElementById('completed-tasks').textContent = stats.completed_tasks;
        document.getElementById('in-progress-tasks').textContent = stats.in_progress_tasks;

        // Load active sprint info
        const sprintInfoDiv = document.getElementById('active-sprint-info');
        if (currentSprint) {
            const sprintStats = await sprintsAPI.stats(currentSprint.id);
            sprintInfoDiv.innerHTML = `
                <div class="space-y-2">
                    <h4 class="font-bold text-lg">${currentSprint.name}</h4>
                    <p class="text-gray-600 dark:text-gray-400">${currentSprint.goal || 'No goal set'}</p>
                    <div class="mt-4">
                        <div class="flex justify-between text-sm mb-1">
                            <span>Progress</span>
                            <span>${sprintStats.completion_rate}%</span>
                        </div>
                        <div class="w-full bg-gray-200 rounded-full h-2">
                            <div class="bg-blue-600 h-2 rounded-full" style="width: ${sprintStats.completion_rate}%"></div>
                        </div>
                    </div>
                    <div class="grid grid-cols-2 gap-4 mt-4">
                        <div>
                            <p class="text-sm text-gray-600 dark:text-gray-400">Tasks</p>
                            <p class="font-bold">${sprintStats.completed_tasks}/${sprintStats.total_tasks}</p>
                        </div>
                        <div>
                            <p class="text-sm text-gray-600 dark:text-gray-400">Days Left</p>
                            <p class="font-bold">${sprintStats.days_remaining}</p>
                        </div>
                    </div>
                </div>
            `;
        } else {
            sprintInfoDiv.innerHTML = '<p class="text-gray-500 dark:text-gray-400">No active sprint</p>';
        }

        // Load recent tasks
        const recentTasks = tasks.slice(0, 5);
        const tasksListDiv = document.getElementById('recent-tasks-list');
        if (recentTasks.length > 0) {
            tasksListDiv.innerHTML = recentTasks.map(task => `
                <div class="border-l-4 ${getPriorityClass(task.priority)} pl-3 py-2 mb-2">
                    <p class="font-medium dark:text-white">${task.title}</p>
                    <p class="text-sm text-gray-600 dark:text-gray-400">${getStatusBadge(task.status)}</p>
                </div>
            `).join('');
        } else {
            tasksListDiv.innerHTML = '<p class="text-gray-500 dark:text-gray-400">No tasks yet</p>';
        }
    } catch (error) {
        showToast('Error loading dashboard: ' + error.message, 'error');
    }
}

// Kanban View
async function loadKanban() {
    try {
        const allTasks = await tasksAPI.list();

        // Group tasks by status
        const tasksByStatus = {
            backlog: [],
            todo: [],
            in_progress: [],
            testing: [],
            done: []
        };

        allTasks.forEach(task => {
            if (tasksByStatus[task.status]) {
                tasksByStatus[task.status].push(task);
            }
        });

        // Render tasks in each column
        Object.keys(tasksByStatus).forEach(status => {
            const column = document.getElementById(`${status}-column`);
            if (column) {
                column.innerHTML = tasksByStatus[status].map(task => createTaskCard(task)).join('');
            }
        });
    } catch (error) {
        showToast('Error loading kanban: ' + error.message, 'error');
    }
}

// Create Task Card
function createTaskCard(task) {
    const project = projects.find(p => p.id === task.project_id);
    return `
        <div class="task-card bg-white dark:bg-gray-800 rounded-lg shadow p-4 ${getPriorityClass(task.priority)}" onclick="showTaskDetail(${task.id})">
            <div class="flex justify-between items-start mb-2">
                <h4 class="font-bold dark:text-white">${task.title}</h4>
                <span class="text-xs px-2 py-1 rounded ${getPriorityBadgeClass(task.priority)}">${task.priority.toUpperCase()}</span>
            </div>
            ${task.description ? `<p class="text-sm text-gray-600 dark:text-gray-400 mb-2 line-clamp-2">${task.description}</p>` : ''}
            <div class="flex items-center justify-between">
                <span class="text-xs text-gray-500 dark:text-gray-400">${project ? project.name : 'Unknown'}</span>
                ${task.tags && task.tags.length > 0 ? `
                    <div class="flex gap-1">
                        ${task.tags.slice(0, 2).map(tag => `<span class="text-xs bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 px-2 py-1 rounded">${tag}</span>`).join('')}
                    </div>
                ` : ''}
            </div>
        </div>
    `;
}

// Sprints View
async function loadSprints() {
    try {
        const allSprints = await sprintsAPI.list();
        const sprintsListDiv = document.getElementById('sprints-list');

        if (allSprints.length > 0) {
            sprintsListDiv.innerHTML = allSprints.map(sprint => createSprintCard(sprint)).join('');
        } else {
            sprintsListDiv.innerHTML = '<p class="text-gray-500 dark:text-gray-400">No sprints yet. Create your first sprint!</p>';
        }
    } catch (error) {
        showToast('Error loading sprints: ' + error.message, 'error');
    }
}

// Create Sprint Card
function createSprintCard(sprint) {
    const project = projects.find(p => p.id === sprint.project_id);
    return `
        <div class="sprint-card bg-white dark:bg-gray-800 rounded-lg shadow p-6">
            <div class="flex justify-between items-start mb-4">
                <div>
                    <h3 class="text-xl font-bold dark:text-white">${sprint.name}</h3>
                    <p class="text-sm text-gray-600 dark:text-gray-400">${project ? project.name : 'Unknown Project'}</p>
                </div>
                <span class="status-badge status-${sprint.status}">${sprint.status}</span>
            </div>
            ${sprint.goal ? `<p class="text-gray-700 dark:text-gray-300 mb-4">${sprint.goal}</p>` : ''}
            <div class="flex justify-between text-sm text-gray-600 dark:text-gray-400 mb-4">
                <span><i class="far fa-calendar mr-1"></i>${formatDate(sprint.start_date)}</span>
                <span><i class="far fa-calendar mr-1"></i>${formatDate(sprint.end_date)}</span>
            </div>
            <div class="flex gap-2">
                ${sprint.status === 'planning' ? `<button onclick="startSprint(${sprint.id})" class="text-sm bg-green-600 hover:bg-green-700 text-white px-3 py-1 rounded">Start</button>` : ''}
                ${sprint.status === 'active' ? `<button onclick="completeSprint(${sprint.id})" class="text-sm bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">Complete</button>` : ''}
                <button onclick="viewSprintDetails(${sprint.id})" class="text-sm bg-gray-600 hover:bg-gray-700 text-white px-3 py-1 rounded">View</button>
                <button onclick="deleteSprint(${sprint.id})" class="text-sm bg-red-600 hover:bg-red-700 text-white px-3 py-1 rounded">Delete</button>
            </div>
        </div>
    `;
}

// Projects View
async function loadProjects() {
    try {
        const allProjects = await projectsAPI.list();
        const projectsListDiv = document.getElementById('projects-list');

        if (allProjects.length > 0) {
            projectsListDiv.innerHTML = allProjects.map(project => createProjectCard(project)).join('');
        } else {
            projectsListDiv.innerHTML = '<p class="text-gray-500 dark:text-gray-400 col-span-3">No projects yet. Create your first project!</p>';
        }
    } catch (error) {
        showToast('Error loading projects: ' + error.message, 'error');
    }
}

// Create Project Card
function createProjectCard(project) {
    return `
        <div class="bg-white dark:bg-gray-800 rounded-lg shadow p-6" style="border-top: 4px solid ${project.color}">
            <h3 class="text-xl font-bold dark:text-white mb-2">${project.name}</h3>
            ${project.description ? `<p class="text-gray-600 dark:text-gray-400 mb-4">${project.description}</p>` : ''}
            <div class="flex gap-2">
                <button onclick="viewProjectDetails(${project.id})" class="text-sm bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">View</button>
                <button onclick="deleteProject(${project.id})" class="text-sm bg-red-600 hover:bg-red-700 text-white px-3 py-1 rounded">Delete</button>
            </div>
        </div>
    `;
}

// Analytics View
async function loadAnalytics() {
    try {
        const velocityData = await analyticsAPI.velocity();
        const tagStats = await analyticsAPI.tags();

        // Display velocity data
        const velocityDiv = document.getElementById('velocity-chart');
        if (velocityData.length > 0) {
            velocityDiv.innerHTML = velocityData.map(v => `
                <div class="mb-4 pb-4 border-b dark:border-gray-700">
                    <div class="flex justify-between items-center mb-2">
                        <span class="font-medium dark:text-white">${v.sprint_name}</span>
                        <span class="text-sm text-gray-600 dark:text-gray-400">${v.completed_tasks} tasks</span>
                    </div>
                    <div class="flex justify-between text-sm text-gray-600 dark:text-gray-400">
                        <span>${formatDate(v.sprint_start)} - ${formatDate(v.sprint_end)}</span>
                        <span>${v.completed_hours}h</span>
                    </div>
                </div>
            `).join('');
        } else {
            velocityDiv.innerHTML = '<p class="text-gray-500 dark:text-gray-400">No completed sprints yet</p>';
        }

        // Display tag statistics
        const tagStatsDiv = document.getElementById('tag-stats');
        if (tagStats.length > 0) {
            tagStatsDiv.innerHTML = tagStats.map(tag => `
                <div class="mb-4 pb-4 border-b dark:border-gray-700">
                    <div class="flex justify-between items-center mb-2">
                        <span class="font-medium dark:text-white">${tag.tag}</span>
                        <span class="text-sm text-gray-600 dark:text-gray-400">${tag.count} tasks</span>
                    </div>
                    <div class="flex gap-4 text-sm">
                        <span class="text-green-600 dark:text-green-400">✓ ${tag.completed}</span>
                        <span class="text-yellow-600 dark:text-yellow-400">⟳ ${tag.in_progress}</span>
                    </div>
                </div>
            `).join('');
        } else {
            tagStatsDiv.innerHTML = '<p class="text-gray-500 dark:text-gray-400">No tags in use yet</p>';
        }
    } catch (error) {
        showToast('Error loading analytics: ' + error.message, 'error');
    }
}

// Modal Functions
function showModal(content) {
    document.getElementById('modal-content').innerHTML = content;
    document.getElementById('modal-overlay').classList.remove('hidden');
    document.getElementById('modal-overlay').classList.add('flex');
}

function hideModal() {
    document.getElementById('modal-overlay').classList.add('hidden');
    document.getElementById('modal-overlay').classList.remove('flex');
}

// Create Project Modal
function showCreateProjectModal() {
    showModal(`
        <h2 class="text-2xl font-bold mb-4 dark:text-white">Create New Project</h2>
        <form onsubmit="createProject(event)" class="space-y-4">
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Project Name</label>
                <input type="text" name="name" required class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
            </div>
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Description</label>
                <textarea name="description" rows="3" class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white"></textarea>
            </div>
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Color</label>
                <input type="color" name="color" value="#3B82F6" class="w-20 h-10 border rounded" />
            </div>
            <div class="flex gap-2">
                <button type="submit" class="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded">Create</button>
                <button type="button" onclick="hideModal()" class="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded">Cancel</button>
            </div>
        </form>
    `);
}

// Create Sprint Modal
function showCreateSprintModal() {
    if (projects.length === 0) {
        showToast('Please create a project first', 'error');
        return;
    }

    showModal(`
        <h2 class="text-2xl font-bold mb-4 dark:text-white">Create New Sprint</h2>
        <form onsubmit="createSprint(event)" class="space-y-4">
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Sprint Name</label>
                <input type="text" name="name" required class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
            </div>
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Goal</label>
                <textarea name="goal" rows="2" class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white"></textarea>
            </div>
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Project</label>
                <select name="project_id" required class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white">
                    ${projects.map(p => `<option value="${p.id}">${p.name}</option>`).join('')}
                </select>
            </div>
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="block text-sm font-medium mb-1 dark:text-gray-300">Start Date</label>
                    <input type="date" name="start_date" required class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
                </div>
                <div>
                    <label class="block text-sm font-medium mb-1 dark:text-gray-300">End Date</label>
                    <input type="date" name="end_date" required class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
                </div>
            </div>
            <div class="flex gap-2">
                <button type="submit" class="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded">Create</button>
                <button type="button" onclick="hideModal()" class="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded">Cancel</button>
            </div>
        </form>
    `);
}

// Create Task Modal
function showCreateTaskModal() {
    if (projects.length === 0) {
        showToast('Please create a project first', 'error');
        return;
    }

    showModal(`
        <h2 class="text-2xl font-bold mb-4 dark:text-white">Create New Task</h2>
        <form onsubmit="createTask(event)" class="space-y-4">
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Task Title</label>
                <input type="text" name="title" required class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
            </div>
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Description</label>
                <textarea name="description" rows="3" class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white"></textarea>
            </div>
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="block text-sm font-medium mb-1 dark:text-gray-300">Project</label>
                    <select name="project_id" required class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white">
                        ${projects.map(p => `<option value="${p.id}">${p.name}</option>`).join('')}
                    </select>
                </div>
                <div>
                    <label class="block text-sm font-medium mb-1 dark:text-gray-300">Sprint</label>
                    <select name="sprint_id" class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white">
                        <option value="">Backlog</option>
                        ${sprints.map(s => `<option value="${s.id}">${s.name}</option>`).join('')}
                    </select>
                </div>
            </div>
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="block text-sm font-medium mb-1 dark:text-gray-300">Priority</label>
                    <select name="priority" class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white">
                        <option value="p1">P1 - Critical</option>
                        <option value="p2">P2 - High</option>
                        <option value="p3" selected>P3 - Medium</option>
                        <option value="p4">P4 - Low</option>
                        <option value="p5">P5 - Very Low</option>
                    </select>
                </div>
                <div>
                    <label class="block text-sm font-medium mb-1 dark:text-gray-300">Status</label>
                    <select name="status" class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white">
                        <option value="backlog">Backlog</option>
                        <option value="todo" selected>To Do</option>
                        <option value="in_progress">In Progress</option>
                        <option value="testing">Testing</option>
                        <option value="done">Done</option>
                    </select>
                </div>
            </div>
            <div>
                <label class="block text-sm font-medium mb-1 dark:text-gray-300">Tags (comma-separated)</label>
                <input type="text" name="tags" placeholder="bug, feature, enhancement" class="w-full px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
            </div>
            <div class="flex gap-2">
                <button type="submit" class="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded">Create</button>
                <button type="button" onclick="hideModal()" class="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded">Cancel</button>
            </div>
        </form>
    `);
}

// Form Handlers
async function createProject(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = {
        name: formData.get('name'),
        description: formData.get('description'),
        color: formData.get('color'),
    };

    try {
        await projectsAPI.create(data);
        showToast('Project created successfully', 'success');
        hideModal();
        await loadInitialData();
        loadProjects();
    } catch (error) {
        showToast('Error creating project: ' + error.message, 'error');
    }
}

async function createSprint(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = {
        name: formData.get('name'),
        goal: formData.get('goal'),
        project_id: parseInt(formData.get('project_id')),
        start_date: formData.get('start_date'),
        end_date: formData.get('end_date'),
    };

    try {
        await sprintsAPI.create(data);
        showToast('Sprint created successfully', 'success');
        hideModal();
        await loadInitialData();
        loadSprints();
    } catch (error) {
        showToast('Error creating sprint: ' + error.message, 'error');
    }
}

async function createTask(event) {
    event.preventDefault();
    const formData = new FormData(event.target);

    const tags = formData.get('tags')
        ? formData.get('tags').split(',').map(t => t.trim()).filter(t => t)
        : [];

    const data = {
        title: formData.get('title'),
        description: formData.get('description'),
        project_id: parseInt(formData.get('project_id')),
        sprint_id: formData.get('sprint_id') ? parseInt(formData.get('sprint_id')) : null,
        priority: formData.get('priority'),
        status: formData.get('status'),
        tags: tags,
    };

    try {
        await tasksAPI.create(data);
        showToast('Task created successfully', 'success');
        hideModal();
        await loadInitialData();
        if (currentView === 'kanban') {
            loadKanban();
        }
    } catch (error) {
        showToast('Error creating task: ' + error.message, 'error');
    }
}

// Action Handlers
async function startSprint(sprintId) {
    try {
        await sprintsAPI.start(sprintId);
        showToast('Sprint started successfully', 'success');
        await loadInitialData();
        loadSprints();
    } catch (error) {
        showToast('Error starting sprint: ' + error.message, 'error');
    }
}

async function completeSprint(sprintId) {
    try {
        await sprintsAPI.complete(sprintId);
        showToast('Sprint completed successfully', 'success');
        await loadInitialData();
        loadSprints();
    } catch (error) {
        showToast('Error completing sprint: ' + error.message, 'error');
    }
}

async function deleteSprint(sprintId) {
    if (!confirm('Are you sure you want to delete this sprint?')) return;

    try {
        await sprintsAPI.delete(sprintId);
        showToast('Sprint deleted successfully', 'success');
        await loadInitialData();
        loadSprints();
    } catch (error) {
        showToast('Error deleting sprint: ' + error.message, 'error');
    }
}

async function deleteProject(projectId) {
    if (!confirm('Are you sure you want to delete this project? This will also delete all associated sprints and tasks.')) return;

    try {
        await projectsAPI.delete(projectId);
        showToast('Project deleted successfully', 'success');
        await loadInitialData();
        loadProjects();
    } catch (error) {
        showToast('Error deleting project: ' + error.message, 'error');
    }
}

async function showTaskDetail(taskId) {
    const task = tasks.find(t => t.id === taskId);
    if (!task) return;

    const project = projects.find(p => p.id === task.project_id);
    const sprint = sprints.find(s => s.id === task.sprint_id);

    showModal(`
        <h2 class="text-2xl font-bold mb-4 dark:text-white">${task.title}</h2>
        <div class="space-y-4">
            <div>
                <span class="text-sm font-medium text-gray-600 dark:text-gray-400">Status:</span>
                ${getStatusBadge(task.status)}
            </div>
            <div>
                <span class="text-sm font-medium text-gray-600 dark:text-gray-400">Priority:</span>
                <span class="ml-2 px-2 py-1 rounded ${getPriorityBadgeClass(task.priority)}">${task.priority.toUpperCase()}</span>
            </div>
            ${task.description ? `<div><p class="text-gray-700 dark:text-gray-300">${task.description}</p></div>` : ''}
            <div>
                <span class="text-sm font-medium text-gray-600 dark:text-gray-400">Project:</span>
                <span class="ml-2 dark:text-white">${project ? project.name : 'Unknown'}</span>
            </div>
            ${sprint ? `<div><span class="text-sm font-medium text-gray-600 dark:text-gray-400">Sprint:</span><span class="ml-2 dark:text-white">${sprint.name}</span></div>` : ''}
            ${task.tags && task.tags.length > 0 ? `
                <div>
                    <span class="text-sm font-medium text-gray-600 dark:text-gray-400">Tags:</span>
                    <div class="flex gap-2 mt-2">
                        ${task.tags.map(tag => `<span class="text-xs bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 px-2 py-1 rounded">${tag}</span>`).join('')}
                    </div>
                </div>
            ` : ''}
            <div class="flex gap-2 pt-4">
                <button onclick="deleteTask(${taskId})" class="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded">Delete Task</button>
                <button onclick="hideModal()" class="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded">Close</button>
            </div>
        </div>
    `);
}

async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task?')) return;

    try {
        await tasksAPI.delete(taskId);
        showToast('Task deleted successfully', 'success');
        hideModal();
        await loadInitialData();
        if (currentView === 'kanban') {
            loadKanban();
        }
    } catch (error) {
        showToast('Error deleting task: ' + error.message, 'error');
    }
}

function viewSprintDetails(sprintId) {
    // Placeholder for detailed sprint view
    showToast('Sprint details view coming soon', 'info');
}

function viewProjectDetails(projectId) {
    // Placeholder for detailed project view
    showToast('Project details view coming soon', 'info');
}

// Utility Functions
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function getPriorityClass(priority) {
    return `priority-${priority}`;
}

function getPriorityBadgeClass(priority) {
    const classes = {
        p1: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
        p2: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200',
        p3: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
        p4: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
        p5: 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-200',
    };
    return classes[priority] || classes.p3;
}

function getStatusBadge(status) {
    const labels = {
        backlog: 'Backlog',
        todo: 'To Do',
        in_progress: 'In Progress',
        testing: 'Testing',
        done: 'Done',
    };
    return `<span class="status-badge status-${status}">${labels[status]}</span>`;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

// Close modal when clicking outside
document.getElementById('modal-overlay').addEventListener('click', (e) => {
    if (e.target.id === 'modal-overlay') {
        hideModal();
    }
});
