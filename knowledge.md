# FAQ

## What is TaskFlow?

TaskFlow is a task management platform designed to help individuals and teams organize, track, and complete their work efficiently. It provides a clean, intuitive interface for creating tasks, setting priorities, assigning due dates, and collaborating with team members — all in one place.

With TaskFlow, users can create projects, break work into manageable tasks, and monitor progress through customizable boards and lists. The platform handles notifications, reminders, and status tracking so you can focus on getting things done rather than managing your workflow.

TaskFlow is available as a web application and exposes a RESTful API for automation and integrations.

## How do I create an account?

1. Go to the TaskFlow sign-up page
2. Enter your email address and choose a password
3. Verify your email by clicking the confirmation link
4. Log in and start creating tasks

## How do I create a new task?

1. Navigate to your desired project
2. Click the **+ New Task** button
3. Enter a title and optional description
4. Set priority (Low, Medium, High, Urgent)
5. Assign a due date if needed
6. Click **Create**

## How do I use the TaskFlow API?

You need to create a Personal Access Token (PAT) and include it as a Bearer token in the `Authorization` header of your API requests.

Example:
```
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.taskflow.example.com/tasks
```

## How do I create a Personal Access Token?

1. Click on your avatar in the top-right corner
2. Select **Settings**
3. Go to the **API Tokens** section
4. Click **Generate New Token**
5. Give it a descriptive name
6. **Copy the token immediately** — it will not be shown again

**Important:** Store your token securely. You cannot retrieve it after closing the dialog.

## What task priorities are available?

TaskFlow supports four priority levels:

- **Low**: No immediate deadline. Will be done when time allows.
- **Medium**: Should be completed soon but is not blocking.
- **High**: Important and time-sensitive.
- **Urgent**: Requires immediate attention; blocking other work.

## What task statuses are available?

Every task moves through the following statuses:

- **Todo**: The task has been created but work has not started.
- **In Progress**: Someone is actively working on the task.
- **Done**: The task has been completed.
- **Archived**: The task is no longer relevant and has been archived.

## How many tasks can I have per project?

Each project supports up to 500 active tasks. Archived tasks do not count toward this limit.

## How many projects can I create?

Free accounts can create up to 5 projects. Pro accounts have unlimited projects.

## Can I assign a task to multiple people?

No. Each task can only have one assignee. If you need multiple people involved, consider breaking the task into subtasks.

## Can I recover a deleted task?

No. Once a task is deleted, it is permanently removed and cannot be restored. Use the **Archive** action instead if you want to keep a record.

## What happens when a task's due date passes?

Overdue tasks are highlighted in red on the board and a notification is sent to the assignee. The task is not deleted — it remains active until manually completed or archived.

## Can I set recurring tasks?

Yes. When creating or editing a task, toggle the **Recurring** option and select a frequency (Daily, Weekly, Monthly). A new task will be created automatically when the previous one is completed.

## How do I filter tasks?

Use the filter bar at the top of the project board. You can filter by:

- **Status** (Todo, In Progress, Done)
- **Priority** (Low, Medium, High, Urgent)
- **Assignee**
- **Due date range**
- **Tags**

## How do I add tags to a task?

1. Open the task details
2. Click the **Tags** field
3. Type a tag name and press Enter
4. You can add up to 10 tags per task

## Can I export my tasks?

Yes. Go to **Project Settings > Export** and choose CSV or JSON format. All tasks including archived ones will be included.

## How do I invite team members to a project?

1. Open the project
2. Click **Settings > Members**
3. Enter the email of the person you want to invite
4. Select their role: **Viewer**, **Editor**, or **Admin**
5. Click **Send Invite**

## What are the team member roles?

- **Viewer**: Can see tasks but cannot edit or create them.
- **Editor**: Can create, edit, and complete tasks.
- **Admin**: Full access including project settings and member management.

## How do I receive notifications?

TaskFlow sends notifications via:

- **In-app**: Badge on the bell icon in the navigation bar.
- **Email**: Sent for task assignments, due date reminders, and mentions.

You can customize notification preferences in **Settings > Notifications**.

## Is there a mobile app?

Not yet. TaskFlow is currently web-only, but the interface is fully responsive and works well on mobile browsers. A dedicated mobile app is on the roadmap.

## How do I contact support?

Email support@taskflow.example.com or use the in-app chat widget available on every page.
