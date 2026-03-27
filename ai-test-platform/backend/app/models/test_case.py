"""
测试用例模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, JSON, ForeignKey
from app.core.database import Base

class TestCase(Base):
    """测试用例表"""
    __tablename__ = 'test_cases'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    test_point_id = Column(Integer, ForeignKey('test_points.id'), comment='测试点ID')
    module = Column(String(100), comment='测试模块')
    case_name = Column(String(200), nullable=False, comment='用例名称')
    steps = Column(Text, comment='操作步骤')
    expected_result = Column(Text, comment='预期结果')
    actual_result = Column(Text, comment='实际结果')
    status = Column(String(50), default='draft', comment='用例状态(draft/reviewed/approved/rejected)')
    priority = Column(String(50), default='medium', comment='用例等级(high/medium/low)')
    is_reviewed = Column(Integer, default=0, comment='是否评审(0/1)')
    reviewer = Column(String(100), comment='评审人')
    reviewed_at = Column(DateTime, comment='评审时间')
    created_by = Column(String(100), comment='创建人')
    updated_by = Column(String(100), comment='更新人')
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'test_point_id': self.test_point_id,
            'module': self.module,
            'case_name': self.case_name,
            'steps': self.steps,
            'expected_result': self.expected_result,
            'actual_result': self.actual_result,
            'status': self.status,
            'priority': self.priority,
            'is_reviewed': self.is_reviewed,
            'reviewer': self.reviewer,
            'reviewed_at': self.reviewed_at.strftime('%Y-%m-%d %H:%M:%S') if self.reviewed_at else None,
            'created_by': self.created_by,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
