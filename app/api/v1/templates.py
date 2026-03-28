from fastapi import APIRouter, HTTPException
from app.templates.email_templates import get_all_templates, get_template_by_id

router = APIRouter(prefix="/templates", tags=["Templates"])


@router.get("")
def list_templates(tag: str | None = None):
    templates = get_all_templates()
    if tag:
        templates = [t for t in templates if tag in t.get("tags", [])]
    return templates


@router.get("/{template_id}")
def get_template(template_id: str):
    t = get_template_by_id(template_id)
    if not t:
        raise HTTPException(404, "Template not found.")
    return t
