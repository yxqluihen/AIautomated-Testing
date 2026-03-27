"""
需求服务
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.requirement import Requirement
from app.models.test_point import TestPoint
from app.models.test_case import TestCase
from app.services.ai_analyzer import BailianAnalyzer
import os
import uuid
from pathlib import Path

class RequirementService:
    """需求服务类"""
    
    # 类级别的AI分析器缓存（单例模式）
    _analyzer = None
    
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = Path('/tmp/ai_test_uploads')
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    @property
    def analyzer(self):
        """延迟初始化AI分析器"""
        if RequirementService._analyzer is None:
            RequirementService._analyzer = BailianAnalyzer()
        return RequirementService._analyzer
    
    def get_requirement_list(self, skip: int = 0, limit: int = 10, status: str = None, title: str = None) -> List[Requirement]:
        """获取需求列表"""
        query = self.db.query(Requirement)
        if status:
            query = query.filter(Requirement.status == status)
        if title:
            query = query.filter(Requirement.title.like(f'%{title}%'))
        query = query.order_by(Requirement.created_at.desc())
        return query.offset(skip).limit(limit).all()

    def get_requirement_count(self, status: str = None, title: str = None) -> int:
        """获取需求总数"""
        query = self.db.query(Requirement)
        if status:
            query = query.filter(Requirement.status == status)
        if title:
            query = query.filter(Requirement.title.like(f'%{title}%'))
        return query.count()
    
    def get_requirement_by_id(self, requirement_id: int) -> Optional[Requirement]:
        """根据ID获取需求"""
        return self.db.query(Requirement).filter(Requirement.id == requirement_id).first()
    
    def create_requirement(self, title: str, description: str, source_type: str, 
                          source_url: str = None, file_path: str = None, user_id: str = None) -> Requirement:
        """创建需求"""
        requirement = Requirement(
            title=title,
            description=description,
            source_type=source_type,
            source_url=source_url,
            file_path=file_path,
            created_by=user_id,
            updated_by=user_id
        )
        self.db.add(requirement)
        self.db.commit()
        self.db.refresh(requirement)
        return requirement
    
    def update_requirement(self, requirement_id: int, **kwargs) -> Optional[Requirement]:
        """更新需求"""
        requirement = self.get_requirement_by_id(requirement_id)
        if not requirement:
            return None
        
        for key, value in kwargs.items():
            if hasattr(requirement, key) and value is not None:
                setattr(requirement, key, value)
        
        requirement.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(requirement)
        return requirement
    
    def delete_requirement(self, requirement_id: int) -> bool:
        """删除需求（级联删除测试点和用例）"""
        requirement = self.get_requirement_by_id(requirement_id)
        if not requirement:
            return False
        
        # 删除相关测试点
        test_points = self.db.query(TestPoint).filter(TestPoint.requirement_id == requirement_id).all()
        for point in test_points:
            # 删除测试点下的用例
            test_cases = self.db.query(TestCase).filter(TestCase.test_point_id == point.id).all()
            for case in test_cases:
                self.db.delete(case)
            self.db.delete(point)
        
        self.db.delete(requirement)
        self.db.commit()
        return True
    
    async def import_requirement_file(self, file, user_id: str = None) -> Dict[str, Any]:
        """导入需求文件并AI解析"""
        # 生成唯一文件名
        file_suffix = file.filename.split('.')[-1]
        file_name = f"requirement_{uuid.uuid4().hex}.{file_suffix}"
        file_path = self.upload_dir / file_name

        # 保存文件
        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)

        # 创建需求记录
        requirement = self.create_requirement(
            title=file.filename,
            description=f"上传文件: {file.filename}",
            source_type='file',
            file_path=str(file_path),
            user_id=user_id
        )

        # 异步AI解析（实际项目中应该使用Celery任务）
        try:
            analysis_result = self.analyzer.parse_requirement_file(str(file_path))
            self.update_requirement(
                requirement_id=requirement.id,
                status='processed',
                ai_analyzed=1,
                analyzed_content=analysis_result
            )
        except Exception as e:
            self.update_requirement(
                requirement_id=requirement.id,
                status='failed'
            )
            return {'success': False, 'error': str(e)}

        return {
            'success': True,
            'requirement_id': requirement.id,
            'analyzed_content': analysis_result
        }
    
    async def import_requirement_url(self, url: str, user_id: str = None) -> Dict[str, Any]:
        """从URL导入需求并AI解析"""
        # 创建需求记录
        requirement = self.create_requirement(
            title=url,
            description=f"URL: {url}",
            source_type='url',
            source_url=url,
            user_id=user_id
        )

        # 异步AI解析
        try:
            analysis_result = self.analyzer.parse_requirement_url(url)
            self.update_requirement(
                requirement_id=requirement.id,
                status='processed',
                ai_analyzed=1,
                analyzed_content=analysis_result
            )
        except Exception as e:
            self.update_requirement(
                requirement_id=requirement.id,
                status='failed'
            )
            return {'success': False, 'error': str(e)}

        return {
            'success': True,
            'requirement_id': requirement.id,
            'analyzed_content': analysis_result
        }
