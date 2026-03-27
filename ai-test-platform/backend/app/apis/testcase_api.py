"""
测试用例管理API
"""
from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.services.testcase_service import TestCaseService

router = APIRouter()

@router.get("/")
async def get_testcases(
    test_point_id: int = None,
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取测试用例列表"""
    service = TestCaseService(db)
    testcases = service.get_testcase_list(
        test_point_id=test_point_id,
        skip=skip,
        limit=limit,
        status=status,
        priority=priority
    )
    return {
        "success": True,
        "data": [tc.to_dict() for tc in testcases],
        "total": len(testcases)
    }

@router.get("/{testcase_id}")
async def get_testcase(testcase_id: int, db: Session = Depends(get_db)):
    """根据ID获取测试用例"""
    service = TestCaseService(db)
    testcase = service.get_testcase_by_id(testcase_id)
    
    if not testcase:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    
    return {"success": True, "data": testcase.to_dict()}

@router.post("/ai/generate/{testpoint_id}")
async def generate_testcases(
    testpoint_id: int,
    db: Session = Depends(get_db),
    user_id: str = Form(default="admin")
):
    """AI生成测试用例"""
    service = TestCaseService(db)
    result = await service.generate_testcases(testpoint_id, user_id)
    
    if result['success']:
        return {"success": True, "data": result}
    else:
        raise HTTPException(status_code=400, detail=result.get('error', '生成失败'))

@router.post("/batch")
async def batch_create_testcases(
    testcases: list,
    db: Session = Depends(get_db),
    user_id: str = Form(default="admin")
):
    """批量创建测试用例"""
    service = TestCaseService(db)
    saved = service.batch_create_testcases(testcases, user_id)
    
    return {
        "success": True,
        "data": [tc.to_dict() for tc in saved],
        "total": len(saved)
    }

@router.post("/")
async def create_testcase(
    test_point_id: int = Form(...),
    module: str = Form(None),
    case_name: str = Form(...),
    steps: str = Form(None),
    expected_result: str = Form(None),
    priority: str = Form("medium"),
    status: str = Form("draft"),
    db: Session = Depends(get_db),
    user_id: str = Form(default="admin")
):
    """创建测试用例"""
    service = TestCaseService(db)
    testcase_data = {
        'test_point_id': test_point_id,
        'module': module,
        'case_name': case_name,
        'steps': steps,
        'expected_result': expected_result,
        'priority': priority,
        'status': status
    }
    
    testcase = service.create_testcase(testcase_data, user_id)
    return {"success": True, "data": testcase.to_dict()}

@router.put("/{testcase_id}")
async def update_testcase(
    testcase_id: int,
    module: Optional[str] = Form(None),
    case_name: Optional[str] = Form(None),
    steps: Optional[str] = Form(None),
    expected_result: Optional[str] = Form(None),
    actual_result: Optional[str] = Form(None),
    status: Optional[str] = Form(None),
    priority: Optional[str] = Form(None),
    is_reviewed: Optional[int] = Form(None),
    reviewer: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """更新测试用例"""
    service = TestCaseService(db)
    kwargs = {}
    if module:
        kwargs['module'] = module
    if case_name:
        kwargs['case_name'] = case_name
    if steps:
        kwargs['steps'] = steps
    if expected_result:
        kwargs['expected_result'] = expected_result
    if actual_result:
        kwargs['actual_result'] = actual_result
    if status:
        kwargs['status'] = status
    if priority:
        kwargs['priority'] = priority
    
    testcase = service.update_testcase(testcase_id, **kwargs)
    
    if not testcase:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    
    # 如果是评审操作
    if is_reviewed is not None:
        testcase = service.update_review_status(
            testcase_id, 
            is_reviewed, 
            reviewer,
            status
        )
    
    return {"success": True, "data": testcase.to_dict()}

@router.delete("/{testcase_id}")
async def delete_testcase(testcase_id: int, db: Session = Depends(get_db)):
    """删除测试用例"""
    service = TestCaseService(db)
    success = service.delete_testcase(testcase_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    
    return {"success": True, "message": "删除成功"}
