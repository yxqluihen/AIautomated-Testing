"""
需求管理API
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.services.requirement_service import RequirementService
from app.models.requirement import Requirement

router = APIRouter()

@router.get("/")
async def get_requirements(
    skip: int = 0,
    limit: int = 10,
    status: Optional[str] = None,
    title: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取需求列表"""
    service = RequirementService(db)
    requirements = service.get_requirement_list(skip=skip, limit=limit, status=status, title=title)
    total = service.get_requirement_count(status=status, title=title)
    return {
        "success": True,
        "data": [req.to_dict(include_analyzed_content=False) for req in requirements],
        "total": total
    }

@router.get("/{requirement_id}")
async def get_requirement(requirement_id: int, db: Session = Depends(get_db)):
    """根据ID获取需求"""
    service = RequirementService(db)
    requirement = service.get_requirement_by_id(requirement_id)

    if not requirement:
        raise HTTPException(status_code=404, detail="需求不存在")

    return {"success": True, "data": requirement.to_dict(include_analyzed_content=True)}

@router.post("/import/file")
async def import_requirement_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: str = Form(default="admin")
):
    """导入需求文件"""
    service = RequirementService(db)
    
    # 检查文件类型
    allowed_extensions = ['pdf', 'doc', 'docx', 'xlsx', 'xls', 'xmind']
    file_extension = file.filename.split('.')[-1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {file_extension}")
    
    # 导入文件
    result = await service.import_requirement_file(file, user_id)
    
    if result['success']:
        return {"success": True, "data": result}
    else:
        raise HTTPException(status_code=500, detail=result.get('error', '导入失败'))

@router.post("/import/url")
async def import_requirement_url(
    url: str = Form(...),
    db: Session = Depends(get_db),
    user_id: str = Form(default="admin")
):
    """从URL导入需求"""
    service = RequirementService(db)
    result = await service.import_requirement_url(url, user_id)
    
    if result['success']:
        return {"success": True, "data": result}
    else:
        raise HTTPException(status_code=500, detail=result.get('error', '导入失败'))

@router.put("/{requirement_id}")
async def update_requirement(
    requirement_id: int,
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    status: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """更新需求"""
    service = RequirementService(db)
    kwargs = {}
    if title:
        kwargs['title'] = title
    if description:
        kwargs['description'] = description
    if status:
        kwargs['status'] = status
    
    requirement = service.update_requirement(requirement_id, **kwargs)
    
    if not requirement:
        raise HTTPException(status_code=404, detail="需求不存在")
    
    return {"success": True, "data": requirement.to_dict()}

@router.delete("/{requirement_id}")
async def delete_requirement(requirement_id: int, db: Session = Depends(get_db)):
    """删除需求"""
    service = RequirementService(db)
    success = service.delete_requirement(requirement_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="需求不存在")
    
    return {"success": True, "message": "删除成功"}
