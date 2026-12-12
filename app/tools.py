from langchain_core.tools import tool
from typing import Optional
from .database import SessionLocal
from . import crud, schemas

@tool
def add_task_tool(
    title: str,
    description: Optional[str] = None,
    priority: str = "medium",
    due_date: Optional[str] = None
) -> dict:
    """
    إضافة مهمة جديدة إلى قائمة المهام في قاعدة البيانات.
    استخدم هذه الأداة عندما يطلب المستخدم إضافة أو تسجيل أو تذكيره بمهمة جديدة.
    - priority: يجب أن تكون 'low' أو 'medium' أو 'high'.
    - due_date: التاريخ بصيغة YYYY-MM-DD إن وجد.
    """
    db = SessionLocal()
    try:
        task_data = schemas.TaskCreate(
            title=title,
            description=description,
            priority=priority if priority in ["low", "medium", "high"] else "medium",
            due_date=due_date
        )
        new_task = crud.create_task(db, task_data)
        return {
            "status": "success",
            "id": new_task.id,
            "title": new_task.title,
            "priority": new_task.priority,
            "due_date": new_task.due_date
        }
    finally:
        db.close()

@tool
def list_tasks_tool(completed: Optional[bool] = None) -> list[dict]:
    """
    عرض المهام المخزنة في قاعدة البيانات.
    - إذا طلب المستخدم المهام غير المنجزة أو المتبقية، مرر completed=False.
    - إذا طلب المهام المنجزة أو المكتملة، مرر completed=True.
    - إذا طلب كل المهام، اترك completed=None.
    """
    db = SessionLocal()
    try:
        tasks = crud.get_tasks(db, completed=completed)
        return [
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "priority": t.priority,
                "is_completed": t.is_completed,
                "due_date": t.due_date
            }
            for t in tasks
        ]
    finally:
        db.close()

@tool
def complete_task_tool(task_id: int) -> dict:
    """
    تحديد مهمة كمكتملة (منجزة) باستخدام رقمها التعريفي (id).
    """
    db = SessionLocal()
    try:
        updated = crud.update_task(db, task_id, schemas.TaskUpdate(is_completed=True))
        if not updated:
            return {"status": "error", "message": f"لا توجد مهمة برقم {task_id}"}
        return {"status": "success", "id": updated.id, "title": updated.title, "is_completed": True}
    finally:
        db.close()

@tool
def delete_task_tool(task_id: int) -> dict:
    """
    حذف مهمة نهائياً من قاعدة البيانات باستخدام رقمها التعريفي (id).
    """
    db = SessionLocal()
    try:
        deleted = crud.delete_task(db, task_id)
        if not deleted:
            return {"status": "error", "message": f"لا توجد مهمة برقم {task_id}"}
        return {"status": "success", "message": f"تم حذف المهمة رقم {task_id}"}
    finally:
        db.close()

# تجميع كل الأدوات في قائمة واحدة
ALL_TOOLS = [add_task_tool, list_tasks_tool, complete_task_tool, delete_task_tool]

@tool
def plan_daily_schedule_tool() -> dict:
    """
    جلب جميع المهام غير المنجزة مرتبة حسب الأولوية (high ثم medium ثم low)
    وتاريخ التسليم لمساعدة الـ Agent على بناء خطة وجدول زمني لليوم.
    """
    db = SessionLocal()
    try:
        tasks = crud.get_tasks(db, completed=False)
        priority_order = {"high": 1, "medium": 2, "low": 3}
        sorted_tasks = sorted(
            tasks,
            key=lambda t: (priority_order.get(t.priority, 2), t.due_date or "9999-12-31")
        )
        return {
            "total_pending": len(sorted_tasks),
            "prioritized_tasks": [
                {
                    "id": t.id,
                    "title": t.title,
                    "priority": t.priority,
                    "due_date": t.due_date,
                    "description": t.description
                }
                for t in sorted_tasks
            ]
        }
    finally:
        db.close()

# حدّث قائمة الأدوات لتشمل أداة التخطيط الجديدة
ALL_TOOLS = [
    add_task_tool,
    list_tasks_tool,
    complete_task_tool,
    delete_task_tool,
    plan_daily_schedule_tool
]