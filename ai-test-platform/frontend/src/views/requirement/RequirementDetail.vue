<template>
  <div class="requirement-detail-container">
    <div class="page-header">
      <div class="header-left">
        <el-icon :size="28" color="#667eea"><Document /></el-icon>
        <h2>需求详情</h2>
      </div>
      <el-button size="large" @click="router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
    </div>

    <div v-loading="loading" class="content-wrapper">
      <!-- 基本信息卡片 -->
      <div class="info-card">
        <div class="card-header">
          <el-icon :size="20" color="#667eea"><InfoFilled /></el-icon>
          <span>需求基本信息</span>
        </div>
        <el-descriptions :column="2" border class="info-descriptions">
          <el-descriptions-item label="需求标题">
            <div class="title-cell">
              <span>{{ requirement?.title || '-' }}</span>
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="需求ID">
            <el-tag type="primary" effect="dark" round>
              {{ requirement?.id || '-' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="来源类型">
            <el-tag v-if="requirement?.source_type === 'file'" type="success" effect="light" round>
              <el-icon><Upload /></el-icon>
              文件上传
            </el-tag>
            <el-tag v-else-if="requirement?.source_type === 'url'" type="primary" effect="light" round>
              <el-icon><Link /></el-icon>
              URL导入
            </el-tag>
            <span v-else>-</span>
          </el-descriptions-item>
          <el-descriptions-item label="处理状态">
            <div class="status-cell" v-if="requirement?.status === 'processed'">
              <span class="status-dot success"></span>
              <span class="status-text">已处理</span>
            </div>
            <div class="status-cell" v-else-if="requirement?.status === 'processing'">
              <span class="status-dot processing"></span>
              <span class="status-text">处理中</span>
            </div>
            <div class="status-cell" v-else-if="requirement?.status === 'failed'">
              <span class="status-dot danger"></span>
              <span class="status-text">失败</span>
            </div>
            <span v-else>-</span>
          </el-descriptions-item>
          <el-descriptions-item label="来源URL" :span="2">
            <el-link v-if="requirement?.source_url" type="primary" :href="requirement.source_url" target="_blank">
              {{ requirement.source_url }}
            </el-link>
            <span v-else class="no-data">-</span>
          </el-descriptions-item>
          <el-descriptions-item label="文件路径" :span="2">
            <el-text v-if="requirement?.file_path" type="info">{{ requirement.file_path }}</el-text>
            <span v-else class="no-data">-</span>
          </el-descriptions-item>
          <el-descriptions-item label="AI分析">
            <el-tag v-if="requirement?.ai_analyzed === 1" type="success" effect="dark" round>
              <el-icon><Check /></el-icon>
              已分析
            </el-tag>
            <el-tag v-else type="warning" effect="plain" round>
              <el-icon><Clock /></el-icon>
              待分析
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            <span class="time-text">{{ requirement?.created_at || '-' }}</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- AI分析结果 -->
      <div v-if="requirement?.analyzed_content" class="analysis-card">
        <div class="card-header">
          <el-icon :size="20" color="#67c23a"><SuccessFilled /></el-icon>
          <span>AI分析结果</span>
        </div>

        <div class="analysis-content">
          <!-- 功能需求列表 -->
          <div class="analysis-section" v-if="requirement.analyzed_content['功能需求列表']?.length">
            <div class="section-header">
              <el-icon color="#409eff"><List /></el-icon>
              <span>功能需求列表</span>
              <el-tag type="primary" size="small">{{ requirement.analyzed_content['功能需求列表'].length }} 项</el-tag>
            </div>
            <div class="requirement-list">
              <div
                class="requirement-item"
                v-for="(req, index) in requirement.analyzed_content['功能需求列表']"
                :key="index"
              >
                <div class="req-header">
                  <span class="req-index">{{ Number(index) + 1 }}</span>
                  <span class="req-name">{{ req.name || req.title }}</span>
                </div>
                <div class="req-desc" v-if="req.description">{{ req.description }}</div>
                <!-- 需求规则点列表 -->
                <div class="req-rules" v-if="req.rules && req.rules.length">
                  <div class="rules-title">需求规则点：</div>
                  <div class="rules-list">
                    <div class="rule-item" v-for="(rule, ruleIndex) in req.rules" :key="ruleIndex">
                      {{ rule }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 非功能需求 -->
          <div class="analysis-section" v-if="requirement.analyzed_content['非功能需求']?.length">
            <div class="section-header">
              <el-icon color="#e6a23c"><WarningFilled /></el-icon>
              <span>非功能需求</span>
              <el-tag type="warning" size="small">{{ requirement.analyzed_content['非功能需求'].length }} 项</el-tag>
            </div>
            <div class="requirement-list">
              <div
                class="requirement-item"
                v-for="(req, index) in requirement.analyzed_content['非功能需求']"
                :key="index"
              >
                <div class="req-header">
                  <el-tag size="small" type="info">{{ req.type }}</el-tag>
                </div>
                <div class="req-desc">{{ req.description }}</div>
              </div>
            </div>
          </div>

          <!-- 业务流程 -->
          <div class="analysis-section" v-if="requirement.analyzed_content['业务流程和用户故事']">
            <div class="section-header">
              <el-icon color="#909399"><Promotion /></el-icon>
              <span>业务流程和用户故事</span>
            </div>
            <div class="flow-content">
              {{ requirement.analyzed_content['业务流程和用户故事'] }}
            </div>
          </div>

          <!-- 边界条件 -->
          <div class="analysis-section" v-if="requirement.analyzed_content['边界条件和约束']?.length">
            <div class="section-header">
              <el-icon color="#f56c6c"><WarnTriangleFilled /></el-icon>
              <span>边界条件和约束</span>
              <el-tag type="danger" size="small">{{ requirement.analyzed_content['边界条件和约束'].length }} 项</el-tag>
            </div>
            <div class="boundary-list">
              <el-tag
                v-for="(cond, index) in requirement.analyzed_content['边界条件和约束']"
                :key="index"
                type="danger"
                effect="light"
                round
              >
                {{ cond }}
              </el-tag>
            </div>
          </div>

          <!-- 潜在风险 -->
          <div class="analysis-section" v-if="requirement.analyzed_content['潜在风险点']?.length">
            <div class="section-header">
              <el-icon color="#f56c6c"><Warning /></el-icon>
              <span>潜在风险点</span>
              <el-tag type="danger" size="small">{{ requirement.analyzed_content['潜在风险点'].length }} 项</el-tag>
            </div>
            <div class="risk-list">
              <div
                class="risk-item"
                v-for="(risk, index) in requirement.analyzed_content['潜在风险点']"
                :key="index"
              >
                <el-icon color="#f56c6c"><Warning /></el-icon>
                <span>{{ risk }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <el-button type="primary" size="large" @click="handleGenerateTestPoints">
          <el-icon><Aim /></el-icon>
          生成测试点
        </el-button>
        <el-button type="success" size="large" @click="handleExportXmind">
          <el-icon><Download /></el-icon>
          导出Xmind
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { requirementAPI, testpointAPI } from '@/api/modules'
import { Document, ArrowLeft, InfoFilled, Upload, Link, Check, Clock, SuccessFilled, List, WarningFilled, Promotion, WarnTriangleFilled, Warning, Aim, Download } from '@element-plus/icons-vue'

interface Requirement {
  id: number
  title: string
  source_type: string
  source_url: string
  file_path: string
  status: string
  ai_analyzed: number
  analyzed_content: any
  created_at: string
}

const route = useRoute()
const router = useRouter()

const requirement = ref<Requirement>()
const loading = ref(false)

// 获取需求详情
const getRequirementDetail = async () => {
  loading.value = true
  try {
    const response = await requirementAPI.getRequirement(Number(route.params.id))
    requirement.value = response.data
    console.log('需求详情:', requirement.value)
  } catch (error) {
    console.error('获取需求详情失败:', error)
    ElMessage.error('获取需求详情失败')
  } finally {
    loading.value = false
  }
}

// 生成测试点
const handleGenerateTestPoints = async () => {
  if (!requirement.value?.id) {
    ElMessage.warning('需求ID不存在')
    return
  }
  try {
    await testpointAPI.analyzeRequirement(requirement.value.id)
    ElMessage.success('测试点生成成功')
    router.push('/testpoints')
  } catch (error) {
    ElMessage.error('测试点生成失败')
  }
}

// 导出Xmind
const handleExportXmind = async () => {
  if (!requirement.value?.id) {
    ElMessage.warning('需求ID不存在')
    return
  }
  try {
    // 直接下载二进制文件
    const response = await fetch(`/api/testpoints/export/xmind/${requirement.value.id}`)
    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || '导出失败')
    }

    const blob = await response.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `测试点_${requirement.value.title || requirement.value.id}.xmind`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
    ElMessage.success('Xmind导出成功')
  } catch (error) {
    console.error('Xmind导出失败:', error)
    ElMessage.error('Xmind导出失败')
  }
}

onMounted(() => {
  getRequirementDetail()
})
</script>

<style scoped>
.requirement-detail-container {
  min-height: 100vh;
  padding: 24px;
  box-sizing: border-box;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-left h2 {
  margin: 0;
  color: white;
  font-size: 24px;
  font-weight: 600;
}

.content-wrapper {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 卡片通用样式 */
.info-card,
.analysis-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #ebeef5;
}

/* 基本信息 */
.title-cell span {
  font-weight: 600;
  color: #303133;
  font-size: 15px;
}

.status-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.status-dot.success {
  background: #67c23a;
}

.status-dot.processing {
  background: #e6a23c;
  animation: pulse 1.5s infinite;
}

.status-dot.danger {
  background: #f56c6c;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.status-text {
  font-weight: 500;
}

.time-text {
  color: #909399;
}

.no-data {
  color: #c0c4cc;
}

/* 分析结果 */
.analysis-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.analysis-section {
  padding: 16px;
  background: #fafafa;
  border-radius: 8px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
}

/* 功能需求/非功能需求列表 */
.requirement-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.requirement-item {
  padding: 12px;
  background: white;
  border-radius: 8px;
  border: 1px solid #ebeef5;
}

.req-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.req-index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 600;
}

.req-name {
  font-weight: 600;
  color: #303133;
}

.req-desc {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
  padding-left: 34px;
}

.req-rules {
  margin-top: 12px;
  padding-left: 34px;
  background: #f5f7fa;
  border-radius: 6px;
  padding: 12px 16px;
  margin-left: 34px;
}

.rules-title {
  font-size: 13px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 8px;
}

.rules-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.rule-item {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  padding: 6px 10px;
  background: #fff;
  border-radius: 4px;
  border-left: 3px solid #409eff;
}

/* 业务流程 */
.flow-content {
  padding: 16px;
  background: white;
  border-radius: 8px;
  color: #606266;
  line-height: 1.8;
  font-size: 14px;
}

/* 边界条件 */
.boundary-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 16px;
  background: white;
  border-radius: 8px;
}

/* 潜在风险 */
.risk-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 16px;
  background: white;
  border-radius: 8px;
}

.risk-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  background: #fef0f0;
  border-radius: 6px;
  color: #f56c6c;
}

/* 操作按钮 */
.action-buttons {
  display: flex;
  gap: 16px;
  justify-content: center;
  padding: 20px 0;
}

.action-buttons :deep(.el-button) {
  min-width: 140px;
  height: 44px;
  font-size: 15px;
}
</style>