"""
测试点分析API
"""
from fastapi import APIRouter, Depends, HTTPException, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
import tempfile
import os
from datetime import datetime

from app.core.database import get_db
from app.services.testpoint_service import TestPointService
from app.utils.xmind_exporter import XmindExporter

router = APIRouter()

@router.get("/")
async def get_testpoints(
    requirement_id: int = None,
    module: str = None,
    point_name: str = None,
    priority: str = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """获取测试点列表"""
    service = TestPointService(db)
    testpoints = service.get_testpoint_list(
        requirement_id=requirement_id,
        module=module,
        point_name=point_name,
        priority=priority,
        skip=skip,
        limit=limit
    )
    # 获取总数（不限制 limit）
    total = service.get_testpoint_count(requirement_id=requirement_id)
    # 获取高优先级数量
    high_priority_count = service.get_testpoint_count(requirement_id=requirement_id, priority='high')
    # 获取已生成用例的测试点数量（状态为 generated）
    generated_count = service.get_testpoint_count_by_status(requirement_id=requirement_id, status='generated')
    return {
        "success": True,
        "data": [tp.to_dict() for tp in testpoints],
        "total": total,
        "high_priority_count": high_priority_count,
        "generated_count": generated_count
    }

@router.get("/{testpoint_id}")
async def get_testpoint(testpoint_id: int, db: Session = Depends(get_db)):
    """根据ID获取测试点"""
    service = TestPointService(db)
    testpoint = service.get_testpoint_by_id(testpoint_id)
    
    if not testpoint:
        raise HTTPException(status_code=404, detail="测试点不存在")
    
    return {"success": True, "data": testpoint.to_dict()}

@router.post("/analyze/{requirement_id}")
async def analyze_requirement(
    requirement_id: int,
    db: Session = Depends(get_db),
    user_id: str = Form(default="admin")
):
    """分析需求生成测试点"""
    service = TestPointService(db)
    result = await service.analyze_requirement(requirement_id, user_id)
    
    if result['success']:
        return {"success": True, "data": result}
    else:
        raise HTTPException(status_code=400, detail=result.get('error', '分析失败'))

@router.post("/batch")
async def batch_create_testpoints(
    testpoints: list,
    db: Session = Depends(get_db),
    user_id: str = Form(default="admin")
):
    """批量创建测试点"""
    service = TestPointService(db)
    saved = service.batch_create_testpoints(testpoints, user_id)
    
    return {
        "success": True,
        "data": [tp.to_dict() for tp in saved],
        "total": len(saved)
    }

@router.put("/{testpoint_id}")
async def update_testpoint(
    testpoint_id: int,
    module: Optional[str] = Form(None),
    point_name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    priority: Optional[str] = Form(None),
    point_type: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """更新测试点"""
    service = TestPointService(db)
    kwargs = {}
    if module:
        kwargs['module'] = module
    if point_name:
        kwargs['point_name'] = point_name
    if description:
        kwargs['description'] = description
    if priority:
        kwargs['priority'] = priority
    if point_type:
        kwargs['point_type'] = point_type
    
    testpoint = service.update_testpoint(testpoint_id, **kwargs)
    
    if not testpoint:
        raise HTTPException(status_code=404, detail="测试点不存在")
    
    return {"success": True, "data": testpoint.to_dict()}

@router.delete("/{testpoint_id}")
async def delete_testpoint(testpoint_id: int, db: Session = Depends(get_db)):
    """删除测试点"""
    service = TestPointService(db)
    success = service.delete_testpoint(testpoint_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="测试点不存在")
    
    return {"success": True, "message": "删除成功"}

@router.get("/export/xmind/{requirement_id}")
async def export_xmind(requirement_id: int, db: Session = Depends(get_db)):
    """导出Xmind格式文件"""
    service = TestPointService(db)
    # 获取所有测试点，不限制数量
    testpoints = service.get_testpoint_list(requirement_id=requirement_id, skip=0, limit=1000)

    if not testpoints:
        raise HTTPException(status_code=404, detail="该需求下没有测试点")

    # 转换为字典列表
    points_data = []
    for tp in testpoints:
        points_data.append({
            'module': tp.module,
            'point_name': tp.point_name,
            'description': tp.description,
            'point_type': tp.point_type,
            'priority': tp.priority
        })

    # 获取需求标题
    from app.models.requirement import Requirement
    requirement = db.query(Requirement).filter(Requirement.id == requirement_id).first()
    title = requirement.title if requirement else "需求测试点"

    # 生成Xmind文件
    exporter = XmindExporter()
    temp_file = tempfile.NamedTemporaryFile(suffix='.xmind', delete=False)
    temp_path = temp_file.name
    temp_file.close()

    try:
        success = exporter.testpoints_to_xmind(points_data, temp_path, title)
        if not success:
            raise HTTPException(status_code=500, detail="生成Xmind文件失败")

        # 读取文件内容
        with open(temp_path, 'rb') as f:
            file_content = f.read()

        # 返回文件流
        filename = f"testpoints_{requirement_id}_{datetime.now().strftime('%Y%m%d')}.xmind"
        return StreamingResponse(
            iter([file_content]),
            media_type='application/octet-stream',
            headers={'Content-Disposition': f"attachment; filename*=UTF-8''{filename}"}
        )
    finally:
        # 清理临时文件
        if os.path.exists(temp_path):
            os.remove(temp_path)
