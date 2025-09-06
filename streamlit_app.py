import streamlit as st
from datetime import datetime
import uuid
import json

st.set_page_config(page_title="To-Do App", layout="centered")

# ---- Helpers ----
def init_state():
    if 'tasks' not in st.session_state:
        st.session_state.tasks = []

def save_tasks_to_file(filename='tasks_export.json'):
    with open(filename, 'w') as f:
        json.dump(st.session_state.tasks, f, default=str, indent=2)
    return filename

def add_task(title, notes, due, priority):
    task = {
        'id': str(uuid.uuid4()),
        'title': title,
        'notes': notes,
        'created': datetime.now().isoformat(),
        'due': due.isoformat() if due else None,
        'priority': priority,
        'done': False
    }
    st.session_state.tasks.append(task)

def toggle_done(task_id):
    for t in st.session_state.tasks:
        if t['id'] == task_id:
            t['done'] = not t['done']
            break

def delete_task(task_id):
    st.session_state.tasks = [t for t in st.session_state.tasks if t['id'] != task_id]

def edit_task(task_id, title, notes, due, priority):
    for t in st.session_state.tasks:
        if t['id'] == task_id:
            t['title'] = title
            t['notes'] = notes
            t['due'] = due.isoformat() if due else None
            t['priority'] = priority
            break

# ---- Init ----
init_state()

# ---- Sidebar: Add new task ----
st.sidebar.header('Add task')
with st.sidebar.form('add_form'):
    title = st.text_input('Title')
    notes = st.text_area('Notes', height=80)
    due = st.date_input('Due date', value=None)
    priority = st.selectbox('Priority', ['Low', 'Medium', 'High'])
    submitted = st.form_submit_button('Add')
    if submitted and title.strip():
        add_task(title.strip(), notes.strip(), due if due else None, priority)
        st.success('Task added')

# ---- Main UI ----
st.title('To-Do List')

col1, col2 = st.columns([3,1])
with col1:
    st.subheader('Tasks')
with col2:
    st.markdown('**Actions**')
    if st.button('Export to JSON'):
        fname = save_tasks_to_file()
        st.success(f'Exported {fname}')

# Filters
show_done = st.checkbox('Show completed', value=True)
priority_filter = st.multiselect('Priority', ['Low', 'Medium', 'High'], default=['Low','Medium','High'])
search = st.text_input('Search title/notes')

# List tasks
filtered = []
for t in st.session_state.tasks:
    if (not show_done) and t['done']:
        continue
    if t['priority'] not in priority_filter:
        continue
    if search and (search.lower() not in t['title'].lower() and search.lower() not in (t['notes'] or '').lower()):
        continue
    filtered.append(t)

if not filtered:
    st.info('No tasks. Add one from the left.')

for t in filtered:
    status = '✅' if t['done'] else '🔲'
    due_str = f" — due {t['due'].split('T')[0]}" if t.get('due') else ''
    st.markdown(f"**{t['title']}**  \n- Priority: {t['priority']}{due_str}  ")
    if t.get('notes'):
        st.write(t['notes'])

    cols = st.columns([1,1,1,4])
    with cols[0]:
        if st.button('Toggle', key=f"toggle-{t['id']}"):
            toggle_done(t['id'])
            st.experimental_rerun()
    with cols[1]:
        if st.button('Edit', key=f"edit-{t['id']}"):
            with st.expander('Edit task'):
                new_title = st.text_input('Title', value=t['title'], key=f"etitle-{t['id']}")
                new_notes = st.text_area('Notes', value=t['notes'], key=f"enotes-{t['id']}")
                new_due = st.date_input('Due date', value=datetime.fromisoformat(t['due']).date() if t.get('due') else None, key=f"edue-{t['id']}")
                new_priority = st.selectbox('Priority', ['Low','Medium','High'], index=['Low','Medium','High'].index(t['priority']), key=f"eprio-{t['id']}")
                if st.button('Save', key=f"save-{t['id']}"):
                    edit_task(t['id'], new_title, new_notes, new_due if new_due else None, new_priority)
                    st.success('Saved')
                    st.experimental_rerun()
    with cols[2]:
        if st.button('Delete', key=f"del-{t['id']}"):
            delete_task(t['id'])
            st.experimental_rerun()
    st.markdown('---')

# Footer: quick stats
total = len(st.session_state.tasks)
done = sum(1 for t in st.session_state.tasks if t['done'])
st.write(f"**{done}/{total} completed**")
