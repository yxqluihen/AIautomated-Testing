"""
需求模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, JSON
from app.core.database import Base

class Requirement(Base):
    """需求表"""
    __tablename__ = 'requirements'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment='需求标题')
    description = Column(Text, comment='需求描述')
    source_type = Column(String(50), comment='需求来源类型(file/url/原型)')
    source_url = Column(String(500), comment='需求来源URL')
    file_path = Column(String(500), comment='文件存储路径')
    status = Column(String(50), default='processing', comment='处理状态(processing/processed/failed)')
    ai_analyzed = Column(Integer, default=0, comment='AI是否已分析(0/1)')
    analyzed_content = Column(JSON, comment='AI分析结果')
    created_by = Column(String(100), comment='创建人')
    updated_by = Column(String(100), comment='更新人')
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self, include_analyzed_content: bool = False):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'source_type': self.source_type,
            'source_url': self.source_url,
            'file_path': self.file_path,
            'status': self.status,
            'ai_analyzed': self.ai_analyzed,
            'created_by': self.created_by,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
        # 仅在详情接口包含分析内容，列表接口不返回以提升性能
        if include_analyzed_content:
            data['analyzed_content'] = self.analyzed_content
        return data
