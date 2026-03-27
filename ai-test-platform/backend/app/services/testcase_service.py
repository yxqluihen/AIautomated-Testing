"""
测试用例服务
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.test_case import TestCase
from app.models.test_point import TestPoint
from app.services.ai_analyzer import BailianAnalyzer

class TestCaseService:
    """测试用例服务类"""
    
    # 类级别的AI分析器缓存
    _analyzer = None
    
    def __init__(self, db: Session):
        self.db = db
    
    @property
    def analyzer(self):
        """延迟初始化AI分析器"""
        if TestCaseService._analyzer is None:
            TestCaseService._analyzer = BailianAnalyzer()
        return TestCaseService._analyzer
    
    def get_testcase_list(self, test_point_id: int = None, 
                         skip: int = 0, limit: int = 20,
                         status: str = None, priority: str = None) -> List[TestCase]:
        """获取测试用例列表"""
        query = self.db.query(TestCase)
        
        if test_point_id:
            query = query.filter(TestCase.test_point_id == test_point_id)
        
        if status:
            query = query.filter(TestCase.status == status)
        
        if priority:
            query = query.filter(TestCase.priority == priority)
        
        query = query.order_by(TestCase.created_at.desc())
        return query.offset(skip).limit(limit).all()
    
    def get_testcase_by_id(self, testcase_id: int) -> Optional[TestCase]:
        """根据ID获取测试用例"""
        return self.db.query(TestCase).filter(TestCase.id == testcase_id).first()
    
    def create_testcase(self, testcase_data: Dict[str, Any], user_id: str = None) -> TestCase:
        """创建测试用例"""
        testcase = TestCase(**testcase_data, created_by=user_id, updated_by=user_id)
        self.db.add(testcase)
        self.db.commit()
        self.db.refresh(testcase)
        return testcase
    
    def batch_create_testcases(self, testcases: List[Dict[str, Any]], user_id: str = None) -> List[TestCase]:
        """批量创建测试用例"""
        testcase_list = []
        for tc_data in testcases:
            tc = TestCase(**tc_data, created_by=user_id, updated_by=user_id)
            self.db.add(tc)
            testcase_list.append(tc)
        
        self.db.commit()
        for tc in testcase_list:
            self.db.refresh(tc)
        return testcase_list
    
    def update_testcase(self, testcase_id: int, **kwargs) -> Optional[TestCase]:
        """更新测试用例"""
        testcase = self.get_testcase_by_id(testcase_id)
        if not testcase:
            return None
        
        for key, value in kwargs.items():
            if hasattr(testcase, key) and value is not None:
                setattr(testcase, key, value)
        
        testcase.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(testcase)
        return testcase
    
    def delete_testcase(self, testcase_id: int) -> bool:
        """删除测试用例"""
        testcase = self.get_testcase_by_id(testcase_id)
        if not testcase:
            return False
        
        self.db.delete(testcase)
        self.db.commit()
        return True
    
    async def generate_testcases(self, test_point_id: int, user_id: str = None) -> Dict[str, Any]:
        """根据测试点生成测试用例"""
        # 获取测试点
        testpoint_service = __import__('app.services.testpoint_service', fromlist=['TestPointService'])
        tp_service = testpoint_service.TestPointService(self.db)
        testpoint = tp_service.get_testpoint_by_id(test_point_id)
            
        if not testpoint:
            return {'success': False, 'error': '测试点不存在'}
        
        # 获取需求上下文
        requirement_context = None
        if testpoint.requirement_id:
            requirement_service = __import__('app.services.requirement_service', fromlist=['RequirementService'])
            req_service = requirement_service.RequirementService(self.db)
            requirement = req_service.get_requirement_by_id(testpoint.requirement_id)
            if requirement and requirement.analyzed_content:
                requirement_context = requirement.analyzed_content
            
        # 调用 AI 生成用例
        testpoint_data = {
            'point_name': testpoint.point_name,
            'description': testpoint.description,
            'module': testpoint.module,
            'point_type': testpoint.point_type
        }
            
        testcases = self.analyzer.generate_testcase(testpoint_data, requirement_context)
            
        # 保存测试用例 - 过滤和映射字段到数据库模型
        saved_testcases = []
        for tc_data in testcases:
            # 只保留数据库模型需要的字段
            mapped_tc_data = {
                'test_point_id': test_point_id,
                'module': tc_data.get('module', testpoint.module),
                'case_name': tc_data.get('case_name', f"测试用例{len(saved_testcases)+1}"),
                'steps': self._extract_steps (tc_data),
                'expected_result': self._extract_expected_result (tc_data),
                'priority': self._map_priority(tc_data.get('priority', 'medium')),
                'status': 'draft',
                'is_reviewed': 1 if tc_data.get('is_reviewed', False) else 0,
            }
            tc = self.create_testcase(mapped_tc_data, user_id)
            saved_testcases.append(tc)
        
        # 更新测试点状态为已生成用例
        tp_service.update_test_point_status(test_point_id, 'generated')
        
        return {
            'success': True,
            'test_point_id': test_point_id,
            'testcase_count': len(saved_testcases)
        }
        
    def _map_priority(self, priority: str) -> str:
        """映射优先级字段到数据库模型格式"""
        # AI 可能返回 P0/P1/P2/P3，需要映射为 high/medium/low
        priority_map = {
            'P0': 'high',
            'P1': 'high',
            'P2': 'medium',
            'P3': 'low',
            'high': 'high',
            'medium': 'medium',
            'low': 'low'
        }
        return priority_map.get(priority, 'medium')
    
    def _extract_steps(self, tc_data: Dict) -> str:
        """提取测试步骤，兼容多种字段名"""
        # 优先使用 steps 字段
        steps = tc_data.get('steps', '')
        if steps:
            return steps
        
        # 如果没有 steps，尝试组合其他字段
        test_data = tc_data.get('test_data', '')
        precondition = tc_data.get('precondition', '')
        
        # 组合为步骤
        result_parts = []
        if precondition:
            result_parts.append(f"前置条件：{precondition}")
        if test_data:
            result_parts.append(f"测试数据：{test_data}")
        
        return '\n'.join(result_parts) if result_parts else ''
    
    def _extract_expected_result(self, tc_data: Dict) -> str:
        """提取预期结果，兼容多种字段名"""
        # 优先使用 expected_result 字段
        expected = tc_data.get('expected_result', '')
        if expected:
            return expected
        
        # 如果没有，尝试使用其他字段
        return tc_data.get('expected', '') or tc_data.get('result', '')
    
    def update_review_status(self, testcase_id: int, is_reviewed: int, 
                            reviewer: str = None, status: str = None) -> Optional[TestCase]:
        """更新用例评审状态"""
        testcase = self.get_testcase_by_id(testcase_id)
        if not testcase:
            return None
        
        testcase.is_reviewed = is_reviewed
        if reviewer:
            testcase.reviewer = reviewer
        if status:
            testcase.status = status
        testcase.reviewed_at = datetime.now()
        
        self.db.commit()
        self.db.refresh(testcase)
        return testcase
