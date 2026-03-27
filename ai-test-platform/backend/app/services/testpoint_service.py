"""
测试点服务
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.test_point import TestPoint
from app.models.requirement import Requirement
from app.services.ai_analyzer import BailianAnalyzer

class TestPointService:
    """测试点服务类"""
    
    # 类级别的AI分析器缓存
    _analyzer = None
    
    def __init__(self, db: Session):
        self.db = db
    
    @property
    def analyzer(self):
        """延迟初始化AI分析器"""
        if TestPointService._analyzer is None:
            TestPointService._analyzer = BailianAnalyzer()
        return TestPointService._analyzer
    
    def get_testpoint_list(self, requirement_id: int = None, 
                          module: str = None, point_name: str = None, priority: str = None,
                          skip: int = 0, limit: int = 10) -> List[TestPoint]:
        """获取测试点列表"""
        query = self.db.query(TestPoint)
        if requirement_id:
            query = query.filter(TestPoint.requirement_id == requirement_id)
        if module:
            query = query.filter(TestPoint.module.like(f"%{module}%"))
        if point_name:
            query = query.filter(TestPoint.point_name.like(f"%{point_name}%"))
        if priority:
            query = query.filter(TestPoint.priority == priority)
        query = query.order_by(TestPoint.created_at.desc())
        return query.offset(skip).limit(limit).all()
    
    def get_testpoint_by_id(self, testpoint_id: int) -> Optional[TestPoint]:
        """根据ID获取测试点"""
        return self.db.query(TestPoint).filter(TestPoint.id == testpoint_id).first()

    def get_testpoint_count(self, requirement_id: int = None, priority: str = None) -> int:
        """获取测试点总数"""
        query = self.db.query(TestPoint)
        if requirement_id:
            query = query.filter(TestPoint.requirement_id == requirement_id)
        if priority:
            query = query.filter(TestPoint.priority == priority)
        return query.count()
    
    def get_testpoint_count_by_status(self, requirement_id: int = None, status: str = None) -> int:
        """根据状态获取测试点数量"""
        query = self.db.query(TestPoint)
        if requirement_id:
            query = query.filter(TestPoint.requirement_id == requirement_id)
        if status:
            query = query.filter(TestPoint.status == status)
        return query.count()
    
    def create_testpoint(self, testpoint_data: Dict[str, Any], user_id: str = None) -> TestPoint:
        """创建测试点"""
        testpoint = TestPoint(**testpoint_data, created_by=user_id, updated_by=user_id)
        self.db.add(testpoint)
        self.db.commit()
        self.db.refresh(testpoint)
        return testpoint
    
    def batch_create_testpoints(self, testpoints: List[Dict[str, Any]], user_id: str = None) -> List[TestPoint]:
        """批量创建测试点"""
        testpoint_list = []
        for tp_data in testpoints:
            tp = TestPoint(**tp_data, created_by=user_id, updated_by=user_id)
            self.db.add(tp)
            testpoint_list.append(tp)
        
        self.db.commit()
        for tp in testpoint_list:
            self.db.refresh(tp)
        return testpoint_list
    
    def update_testpoint(self, testpoint_id: int, **kwargs) -> Optional[TestPoint]:
        """更新测试点"""
        testpoint = self.get_testpoint_by_id(testpoint_id)
        if not testpoint:
            return None
        
        for key, value in kwargs.items():
            if hasattr(testpoint, key) and value is not None:
                setattr(testpoint, key, value)
        
        testpoint.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(testpoint)
        return testpoint
    
    def delete_testpoint(self, testpoint_id: int) -> bool:
        """删除测试点（级联删除用例）"""
        testpoint = self.get_testpoint_by_id(testpoint_id)
        if not testpoint:
            return False
        
        # 删除相关测试用例
        from app.models.test_case import TestCase
        test_cases = self.db.query(TestCase).filter(TestCase.test_point_id == testpoint_id).all()
        for case in test_cases:
            self.db.delete(case)
        
        self.db.delete(testpoint)
        self.db.commit()
        return True
    
    async def analyze_requirement(self, requirement_id: int, user_id: str = None) -> Dict[str, Any]:
        """分析需求生成测试点"""
        # 获取需求
        from app.services.requirement_service import RequirementService
        requirement_service = RequirementService(self.db)
        requirement = requirement_service.get_requirement_by_id(requirement_id)
        
        if not requirement:
            return {'success': False, 'error': '需求不存在'}
        
        if not requirement.ai_analyzed:
            return {'success': False, 'error': '需求尚未AI分析'}
        
        # 调用AI生成测试点
        analysis_content = requirement.analyzed_content or {}
        testpoints = self.analyzer.generate_testpoints(analysis_content)
        
        # 保存测试点
        saved_testpoints = []
        for tp_data in testpoints:
            tp_data['requirement_id'] = requirement_id
            tp = self.create_testpoint(tp_data, user_id)
            saved_testpoints.append(tp)
        
        # 更新需求状态
        self.update_testpoint_status(requirement_id, 'analyzed')
        
        return {
            'success': True,
            'requirement_id': requirement_id,
            'testpoint_count': len(saved_testpoints)
        }
    
    def update_testpoint_status(self, requirement_id: int, status: str):
        """更新需求的测试点分析状态"""
        requirement = self.db.query(Requirement).filter(Requirement.id == requirement_id).first()
        if requirement:
            requirement.status = status
            self.db.commit()
    
    def update_test_point_status(self, test_point_id: int, status: str):
        """更新测试点的状态"""
        testpoint = self.get_testpoint_by_id(test_point_id)
        if testpoint:
            testpoint.status = status
            testpoint.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(testpoint)
            return testpoint
        return None
    
    def export_xmind(self, requirement_id: int) -> Dict[str, Any]:
        """导出Xmind格式"""
        testpoints = self.get_testpoint_list(requirement_id=requirement_id)
        
        # 构建Xmind结构
        xmind_data = {
            'topic': '需求测试点',
            'children': []
        }
        
        # 按模块分组
        modules = {}
        for tp in testpoints:
            module = tp.module or '未分类'
            if module not in modules:
                modules[module] = []
            modules[module].append(tp)
        
        for module, points in modules.items():
            module_node = {
                'topic': module,
                'children': []
            }
            
            for tp in points:
                point_node = {
                    'topic': tp.point_name,
                    'details': tp.description,
                    'tags': [tp.point_type, tp.priority] if tp.point_type else [tp.priority]
                }
                module_node['children'].append(point_node)
            
            xmind_data['children'].append(module_node)
        
        return xmind_data
