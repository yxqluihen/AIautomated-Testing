<template>
  <div class="home-container">
    <!-- 欢迎区域 -->
    <div class="welcome-section">
      <div class="welcome-content">
        <h1>欢迎使用 AI 自动化测试平台</h1>
        <p>基于阿里云百炼服务，支持需求管理、测试点分析、测试用例设计的全流程AI测试解决方案</p>
      </div>
      <div class="welcome-illustration">
        <el-icon :size="120" color="rgba(255,255,255,0.3)"><Aim /></el-icon>
      </div>
    </div>

    <!-- 数据统计卡片 -->
    <div class="stats-cards">
      <div class="stat-card" v-for="(stat, index) in statsCards" :key="index">
        <div class="stat-icon" :style="{ background: stat.gradient }">
          <el-icon :size="32" color="white">
            <component :is="stat.icon" />
          </el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stat.value }}</span>
          <span class="stat-label">{{ stat.label }}</span>
        </div>
      </div>
    </div>

    <!-- 功能快捷入口 -->
    <div class="shortcut-section">
      <div class="section-header">
        <el-icon :size="24" color="#667eea"><Menu /></el-icon>
        <h2>快捷操作</h2>
      </div>
      <div class="actions-grid">
        <div
          v-for="action in actions"
          :key="action.path"
          class="action-card"
          @click="navigateTo(action.path)"
        >
          <div class="action-icon-wrapper" :style="{ background: action.gradient }">
            <el-icon :size="36" color="white">
              <component :is="action.icon" />
            </el-icon>
          </div>
          <div class="action-content">
            <h3>{{ action.name }}</h3>
            <p>{{ action.description }}</p>
          </div>
          <el-icon class="action-arrow"><ArrowRight /></el-icon>
        </div>
      </div>
    </div>

    <!-- 最近活动 -->
    <div class="activity-section">
      <div class="section-header">
        <el-icon :size="24" color="#667eea"><Clock /></el-icon>
        <h2>最近活动</h2>
      </div>
      <div class="activity-list">
        <div
          v-for="(activity, index) in recentActivities"
          :key="index"
          class="activity-item"
        >
          <div class="activity-icon" :class="activity.status">
            <el-icon>
              <Check v-if="activity.status === 'success'" />
              <Warning v-else />
            </el-icon>
          </div>
          <div class="activity-content">
            <span class="activity-action">{{ activity.action }}</span>
            <span class="activity-user">{{ activity.user }}</span>
          </div>
          <span class="activity-time">{{ activity.time }}</span>
        </div>
      </div>
    </div>

    <!-- 特色功能展示 -->
    <div class="features-section">
      <div class="section-header">
        <el-icon :size="24" color="#667eea"><Star /></el-icon>
        <h2>平台特色</h2>
      </div>
      <div class="features-grid">
        <div class="feature-card" v-for="(feature, index) in features" :key="index">
          <div class="feature-icon" :style="{ background: feature.gradient }">
            <el-icon :size="28" color="white">
              <component :is="feature.icon" />
            </el-icon>
          </div>
          <h3>{{ feature.title }}</h3>
          <p>{{ feature.description }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Aim, Menu, ArrowRight, Clock, Star, Document, Plus, Lightning, Check, Warning, Files, DataAnalysis, Cpu } from '@element-plus/icons-vue'

const router = useRouter()

// 统计数据
const statsCards = ref([
  { value: 40, label: '总需求数', icon: Document, gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
  { value: 10, label: '已分析需求', icon: Lightning, gradient: 'linear-gradient(135deg, #67c23a 0%, #85ce61 100%)' },
  { value: 256, label: '测试点总数', icon: Files, gradient: 'linear-gradient(135deg, #e6a23c 0%, #ebb562 100%)' },
  { value: 560, label: '测试用例总数', icon: Check, gradient: 'linear-gradient(135deg, #f56c6c 0%, #f78989 100%)' },
])

// 快捷操作
interface Action {
  path: string
  name: string
  description: string
  icon: any
  gradient: string
}

const actions = ref<Action[]>([
  {
    path: '/requirements/add',
    name: '新增需求',
    description: '上传文件或导入URL，AI智能分析需求',
    icon: Plus,
    gradient: 'linear-gradient(135deg, #67c23a 0%, #85ce61 100%)',
  },
  {
    path: '/requirements',
    name: '需求列表',
    description: '查看和管理所有需求文档',
    icon: Document,
    gradient: 'linear-gradient(135deg, #409eff 0%, #66b1ff 100%)',
  },
  {
    path: '/testpoints',
    name: '测试点分析',
    description: 'AI自动生成全面的测试点',
    icon: DataAnalysis,
    gradient: 'linear-gradient(135deg, #e6a23c 0%, #ebb562 100%)',
  },
  {
    path: '/testcases',
    name: '测试用例',
    description: '管理测试用例和执行记录',
    icon: Cpu,
    gradient: 'linear-gradient(135deg, #f56c6c 0%, #f78989 100%)',
  },
])

// 最近活动
interface Activity {
  time: string
  user: string
  action: string
  status: string
}

const recentActivities = ref<Activity[]>([
  { time: '2025-03-24 10:30:00', user: '管理员', action: '导入需求：登录功能', status: 'success' },
  { time: '2025-03-24 09:15:00', user: '管理员', action: '生成测试点', status: 'success' },
  { time: '2025-03-23 16:45:00', user: '管理员', action: '导入需求：注册功能', status: 'success' },
  { time: '2025-03-23 14:20:00', user: '管理员', action: '添加测试用例', status: 'success' },
  { time: '2025-03-22 11:00:00', user: '管理员', action: '分析需求', status: 'success' },
])

// 特色功能
const features = ref([
  {
    title: 'AI智能分析',
    description: '基于阿里云百炼大模型，自动解析需求文档，提取功能点',
    icon: Lightning,
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  },
  {
    title: '测试点自动生成',
    description: '根据需求分析结果，智能生成覆盖全面的测试点',
    icon: DataAnalysis,
    gradient: 'linear-gradient(135deg, #67c23a 0%, #85ce61 100%)',
  },
  {
    title: '用例自动设计',
    description: '为每个测试点生成详细的测试用例，包含操作步骤和预期结果',
    icon: Document,
    gradient: 'linear-gradient(135deg, #409eff 0%, #66b1ff 100%)',
  },
  {
    title: '原型理解能力',
    description: '支持墨刀、Axure RP等原型工具，自动识别UI元素和交互逻辑',
    icon: Cpu,
    gradient: 'linear-gradient(135deg, #e6a23c 0%, #ebb562 100%)',
  },
])

// 导航
const navigateTo = (path: string) => {
  router.push(path)
}
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  padding: 24px;
  box-sizing: border-box;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* 欢迎区域 */
.welcome-section {
  position: relative;
  background: linear-gradient(135deg, rgba(255,255,255,0.15) 0%, rgba(255,255,255,0.05) 100%);
  border-radius: 16px;
  padding: 40px;
  margin-bottom: 24px;
  overflow: hidden;
}

.welcome-content {
  position: relative;
  z-index: 1;
}

.welcome-content h1 {
  color: white;
  font-size: 32px;
  font-weight: 700;
  margin: 0 0 16px;
}

.welcome-content p {
  color: rgba(255,255,255,0.9);
  font-size: 16px;
  max-width: 600px;
  line-height: 1.6;
}

.welcome-illustration {
  position: absolute;
  right: 40px;
  top: 50%;
  transform: translateY(-50%);
  opacity: 0.5;
}

/* 统计卡片 */
.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-4px);
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

/* 通用区块标题 */
.section-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
}

.section-header h2 {
  color: white;
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

/* 快捷操作 */
.shortcut-section {
  margin-bottom: 24px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.action-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.action-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.action-icon-wrapper {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.action-content {
  flex: 1;
  min-width: 0;
}

.action-content h3 {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.action-content p {
  margin: 0;
  font-size: 13px;
  color: #909399;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.action-arrow {
  color: #c0c4cc;
  flex-shrink: 0;
}

/* 最近活动 */
.activity-section {
  margin-bottom: 24px;
}

.activity-list {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 0;
  border-bottom: 1px solid #ebeef5;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-icon {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.activity-icon.success {
  background: #f0f9eb;
  color: #67c23a;
}

.activity-icon.warning {
  background: #fdf6ec;
  color: #e6a23c;
}

.activity-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.activity-action {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.activity-user {
  font-size: 12px;
  color: #909399;
}

.activity-time {
  font-size: 13px;
  color: #909399;
  flex-shrink: 0;
}

/* 特色功能 */
.features-section {
  margin-bottom: 24px;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.feature-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s;
}

.feature-card:hover {
  transform: translateY(-4px);
}

.feature-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}

.feature-card h3 {
  margin: 0 0 10px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.feature-card p {
  margin: 0;
  font-size: 13px;
  color: #909399;
  line-height: 1.6;
}

/* 响应式 */
@media (max-width: 1200px) {
  .stats-cards,
  .actions-grid,
  .features-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .stats-cards,
  .actions-grid,
  .features-grid {
    grid-template-columns: 1fr;
  }

  .welcome-section {
    padding: 24px;
  }

  .welcome-content h1 {
    font-size: 24px;
  }

  .welcome-illustration {
    display: none;
  }
}
</style>