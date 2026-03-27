"""
测试点模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from app.core.database import Base

class TestPoint(Base):
    """测试点表"""
    __tablename__ = 'test_points'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    requirement_id = Column(Integer, ForeignKey('requirements.id'), comment='需求ID')
    module = Column(String(100), comment='测试模块')
    point_name = Column(String(200), comment='测试点名称')
    description = Column(Text, comment='测试点描述')
    priority = Column(String(50), default='high', comment='优先级(high/medium/low)')
    point_type = Column(String(50), comment='测试点类型(功能/性能/安全/兼容性等)')
    xmind_data = Column(JSON, comment='Xmind格式数据')
    status = Column(String(50), default='pending', comment='状态(pending/analyzed/generated)')
    created_by = Column(String(100), comment='创建人')
    updated_by = Column(String(100), comment='更新人')
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'requirement_id': self.requirement_id,
            'module': self.module,
            'point_name': self.point_name,
            'description': self.description,
            'priority': self.priority,
            'point_type': self.point_type,
            'xmind_data': self.xmind_data,
            'status': self.status,
            'created_by': self.created_by,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
