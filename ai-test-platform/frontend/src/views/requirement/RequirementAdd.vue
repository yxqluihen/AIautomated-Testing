<template>
  <div class="requirement-add-container">
    <div class="page-header">
      <h2>新增需求</h2>
      <el-button @click="router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
    </div>

    <el-card class="form-card">
      <el-steps :active="activeStep" finish-status="success" align-center>
        <el-step title="选择需求来源" />
        <el-step title="上传文件或输入URL" />
        <el-step title="AI分析" />
      </el-steps>

      <!-- 步骤1: 选择来源类型 -->
      <div v-show="activeStep === 0" class="step-content source-type-step">
        <div class="source-cards">
          <div
            class="source-card"
            :class="{ active: sourceType === 'file' }"
            @click="handleSourceTypeChange('file')"
          >
            <div class="card-icon">
              <el-icon :size="48"><UploadFilled /></el-icon>
            </div>
            <h3>文件上传</h3>
            <p>支持 Word、PDF、Excel、Xmind 格式</p>
          </div>
          <div
            class="source-card"
            :class="{ active: sourceType === 'url' }"
            @click="handleSourceTypeChange('url')"
          >
            <div class="card-icon url-icon">
              <el-icon :size="48"><Link /></el-icon>
            </div>
            <h3>URL导入</h3>
            <p>支持普通网页、墨刀原型、Axure RP</p>
          </div>
        </div>
      </div>

      <!-- 步骤2: 上传或输入 -->
      <div v-show="activeStep === 1" class="step-content upload-or-url-step">
        <!-- 文件上传模式 -->
        <div v-if="sourceType === 'file'" class="file-upload-area">
          <el-upload
            ref="uploadRef"
            class="file-uploader"
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleFileChange"
            :accept="'.pdf,.doc,.docx,.xlsx,.xls,.xmind'"
            drag
          >
            <div class="upload-content">
              <el-icon class="upload-icon" :size="64"><UploadFilled /></el-icon>
              <div class="upload-text">
                <p class="main-text">点击或拖拽文件到此处上传</p>
                <p class="sub-text">支持 .pdf .doc .docx .xlsx .xls .xmind 格式</p>
              </div>
            </div>
          </el-upload>

          <!-- 已选择文件展示 -->
          <div v-if="selectedFile" class="selected-file">
            <div class="file-card">
              <el-icon :size="32" color="#409eff"><Document /></el-icon>
              <div class="file-details">
                <span class="file-name">{{ getFileName(selectedFile) }}</span>
                <span class="file-size">{{ getFileSize(selectedFile) }}</span>
              </div>
              <el-button type="danger" circle @click="clearFile">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
            <el-button type="success" size="large" @click="handleUpload" :loading="uploading">
              <el-icon v-if="!uploading"><Promotion /></el-icon>
              {{ uploading ? '上传分析中...' : '上传并AI分析' }}
            </el-button>
          </div>
        </div>

        <!-- URL输入模式 -->
        <div v-else class="url-input-area">
          <el-form :model="urlForm" class="url-form" :rules="urlRules" @submit.prevent="handleImportFromUrl">
            <el-form-item prop="url">
              <el-input
                v-model="urlForm.url"
                placeholder="请输入URL地址，例如：https://www.example.com"
                size="large"
              >
                <template #prefix>
                  <el-icon><Link /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" size="large" @click="handleImportFromUrl" :loading="importing">
                <el-icon v-if="!importing"><Promotion /></el-icon>
                {{ importing ? '导入分析中...' : '导入并AI分析' }}
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>

      <!-- 步骤3: 分析结果 -->
      <div v-show="activeStep === 2" class="step-content analysis-step">
        <div v-if="!analysisResult" class="loading-state">
          <el-result icon="info" title="AI分析中">
            <template #sub-title>
              <p>正在分析需求内容，请稍候...</p>
              <el-progress :percentage="100" :indeterminate="true" :stroke-width="8" />
            </template>
          </el-result>
        </div>
        <div v-else class="result-preview">
          <div class="result-header">
            <el-icon color="#67c23a" :size="32"><SuccessFilled /></el-icon>
            <h3>AI分析完成</h3>
          </div>

          <el-descriptions :column="2" border class="result-descriptions">
            <el-descriptions-item label="需求标题">
              {{ analysisResult.title || analysisResult['功能需求列表']?.[0]?.name || '未知需求' }}
            </el-descriptions-item>
            <el-descriptions-item label="功能需求">
              <el-tag type="success">{{ analysisResult['功能需求列表']?.length || 0 }} 项</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="非功能需求">
              <el-tag type="info">{{ analysisResult['非功能需求']?.length || 0 }} 项</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="边界条件">
              <el-tag type="warning">{{ analysisResult['边界条件和约束']?.length || 0 }} 项</el-tag>
            </el-descriptions-item>
          </el-descriptions>

          <div v-if="analysisResult['业务流程和用户故事']" class="result-section">
            <h4>业务流程</h4>
            <p>{{ analysisResult['业务流程和用户故事'] }}</p>
          </div>

          <div v-if="analysisResult['潜在风险点']?.length" class="result-section">
            <h4>潜在风险</h4>
            <div class="risk-tags">
              <el-tag v-for="(risk, index) in analysisResult['潜在风险点']" :key="index" type="danger">
                {{ risk }}
              </el-tag>
            </div>
          </div>

          <div class="result-actions">
            <el-button type="primary" size="large" @click="handleSave">
              <el-icon><Check /></el-icon>
              保存需求
            </el-button>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { requirementAPI } from '@/api/modules'
import type { UploadFile } from 'element-plus'
import { UploadFilled, Link, Close, Promotion, SuccessFilled, Check, ArrowLeft } from '@element-plus/icons-vue'

const router = useRouter()

// 步骤
const activeStep = ref(0)

// 来源类型
const sourceType = ref<'file' | 'url'>('file')

// 文件相关
const uploadRef = ref()
const selectedFile = ref<File | null>(null)
const uploading = ref(false)

// URL表单
const urlForm = ref({
  url: '',
})
const urlRules = {
  url: [
    { required: true, message: '请输入URL地址', trigger: 'blur' },
    { type: 'string', pattern: /^https?:\/\/.+/, message: '请输入有效的URL地址', trigger: 'blur' }
  ],
}

// 分析结果
const analysisResult = ref<any>(null)
const importing = ref(false)

// 来源类型变化
const handleSourceTypeChange = (value: 'file' | 'url') => {
  sourceType.value = value
  activeStep.value = 1
}

// 文件选择变化
const handleFileChange = (uploadFile: UploadFile) => {
  if (uploadFile.raw) {
    selectedFile.value = uploadFile.raw
    ElMessage.success(`已选择: ${uploadFile.name}`)
  }
}

// 清除文件
const clearFile = () => {
  selectedFile.value = null
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
}

// 获取文件名
const getFileName = (file: File) => {
  return file?.name || ''
}

// 获取文件大小
const getFileSize = (file: File) => {
  if (!file) return ''
  const size = file.size
  if (size < 1024) return `${size} B`
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`
  return `${(size / (1024 * 1024)).toFixed(1)} MB`
}

// 上传文件
const handleUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  uploading.value = true
  const formData = new FormData()
  formData.append('file', selectedFile.value)

  try {
    ElMessage.info('正在上传并分析...')
    activeStep.value = 2

    const response: any = await requirementAPI.importFile(formData)
    console.log('文件上传响应:', response)

    if (response?.data?.analyzed_content) {
      analysisResult.value = response.data.analyzed_content
    } else if (response?.analyzed_content) {
      analysisResult.value = response.analyzed_content
    } else if (response?.data) {
      analysisResult.value = response.data
    }

    console.log('分析结果:', analysisResult.value)
    ElMessage.success('需求分析成功')
  } catch (error: any) {
    console.error('文件上传失败:', error)
    const errorMessage = error.response?.data?.detail || error.response?.data?.message || error.message || '未知错误'
    ElMessage.error(`上传失败：${errorMessage}`)
    activeStep.value = 1
  } finally {
    uploading.value = false
  }
}

// 从 URL 导入
const handleImportFromUrl = async () => {
  if (!urlForm.value.url) {
    ElMessage.warning('请输入 URL 地址')
    return
  }

  importing.value = true
  try {
    ElMessage.info('正在导入并分析...')
    activeStep.value = 2

    const response: any = await requirementAPI.importUrl(urlForm.value.url)
    console.log('URL导入响应:', response)

    if (response?.data?.analyzed_content) {
      analysisResult.value = response.data.analyzed_content
    } else if (response?.analyzed_content) {
      analysisResult.value = response.analyzed_content
    } else if (response?.data) {
      analysisResult.value = response.data
    }

    console.log('分析结果:', analysisResult.value)
    ElMessage.success('需求分析成功')
  } catch (error: any) {
    console.error('URL 导入失败:', error)
    const errorMessage = error.response?.data?.detail || error.response?.data?.message || error.message || '未知错误'
    ElMessage.error(`导入失败：${errorMessage}`)
    activeStep.value = 1
  } finally {
    importing.value = false
  }
}

// 保存需求
const handleSave = () => {
  ElMessage.success('需求保存成功')
  router.push('/requirements')
}
</script>

<style scoped>
.requirement-add-container {
  min-height: 100vh;
  padding: 24px;
  box-sizing: border-box;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  overflow: hidden;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  color: white;
  margin: 0;
  font-size: 24px;
  font-weight: 600;
}

.form-card {
  max-width: 900px;
  margin: 0 auto;
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.step-content {
  padding: 40px 20px;
  min-height: 300px;
}

/* 步骤1: 来源选择 */
.source-type-step .source-cards {
  display: flex;
  justify-content: center;
  gap: 40px;
}

.source-card {
  width: 280px;
  padding: 40px 30px;
  border: 2px solid #e4e7ed;
  border-radius: 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: #fafafa;
}

.source-card:hover {
  border-color: #409eff;
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(64, 158, 255, 0.15);
}

.source-card.active {
  border-color: #409eff;
  background: linear-gradient(135deg, #ecf5ff 0%, #d9ecff 100%);
}

.card-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  border-radius: 50%;
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.card-icon.url-icon {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
}

.source-card h3 {
  margin: 0 0 12px;
  font-size: 20px;
  color: #303133;
}

.source-card p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

/* 步骤2: 上传/URL输入 */
.file-upload-area {
  max-width: 600px;
  margin: 0 auto;
}

.file-uploader {
  width: 100%;
}

.file-uploader :deep(.el-upload) {
  width: 100%;
}

.file-uploader :deep(.el-upload-dragger) {
  width: 100%;
  height: 200px;
  border: 2px dashed #dcdfe6;
  border-radius: 12px;
  background: #fafafa;
  transition: all 0.3s;
}

.file-uploader :deep(.el-upload-dragger:hover) {
  border-color: #409eff;
  background: #ecf5ff;
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.upload-icon {
  color: #c0c4cc;
  margin-bottom: 16px;
}

.upload-text .main-text {
  font-size: 16px;
  color: #606266;
  margin: 0 0 8px;
}

.upload-text .sub-text {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

.selected-file {
  margin-top: 24px;
  text-align: center;
}

.file-card {
  display: inline-flex;
  align-items: center;
  gap: 16px;
  padding: 16px 24px;
  background: #f5f7fa;
  border-radius: 12px;
  margin-bottom: 20px;
}

.file-details {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.file-name {
  font-size: 15px;
  font-weight: 500;
  color: #303133;
}

.file-size {
  font-size: 13px;
  color: #909399;
}

/* URL输入 */
.url-input-area {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.url-form .el-input {
  font-size: 16px;
}

/* 步骤3: 分析结果 */
.analysis-step {
  text-align: center;
}

.loading-state {
  padding: 60px 0;
}

.result-preview {
  text-align: left;
  max-width: 700px;
  margin: 0 auto;
}

.result-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
  justify-content: center;
}

.result-header h3 {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.result-descriptions {
  margin-bottom: 20px;
}

.result-section {
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.result-section h4 {
  margin: 0 0 12px;
  color: #303133;
  font-size: 15px;
}

.result-section p {
  margin: 0;
  color: #606266;
  line-height: 1.6;
}

.risk-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.result-actions {
  text-align: center;
  margin-top: 30px;
}
</style>