<template>
  <div class="requirement-list-container">
    <div class="page-header">
      <div class="header-left">
        <el-icon :size="28" color="#667eea"><List /></el-icon>
        <h2>需求列表</h2>
      </div>
      <el-button type="primary" size="large" @click="handleAddRequirement" class="add-btn">
        <el-icon><Plus /></el-icon>
        新增需求
      </el-button>
    </div>

    <!-- 筛选条件 -->
    <div class="filter-section">
      <div class="filter-card">
        <el-form :inline="true" :model="searchForm" class="filter-form">
          <el-form-item label="需求标题" class="form-item">
            <el-input
              v-model="searchForm.title"
              placeholder="请输入标题"
              clearable
              prefix-icon="Search"
              size="large"
            />
          </el-form-item>
          <el-form-item label="来源类型" class="form-item">
            <el-select
              v-model="searchForm.sourceType"
              placeholder="请选择来源"
              clearable
              size="large"
            >
              <el-option label="文件上传" value="file">
                <el-icon><Document /></el-icon>
                文件上传
              </el-option>
              <el-option label="URL导入" value="url">
                <el-icon><Link /></el-icon>
                URL导入
              </el-option>
            </el-select>
          </el-form-item>
          <el-form-item label="处理状态" class="form-item">
            <el-select
              v-model="searchForm.status"
              placeholder="请选择状态"
              clearable
              size="large"
            >
              <el-option label="处理中" value="processing" />
              <el-option label="已处理" value="processed" />
              <el-option label="失败" value="failed" />
            </el-select>
          </el-form-item>
          <el-form-item class="form-item btn-group">
            <el-button type="primary" size="large" @click="handleSearch">
              <el-icon><Search /></el-icon>
              查询
            </el-button>
            <el-button size="large" @click="handleReset">
              <el-icon><RefreshRight /></el-icon>
              重置
            </el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-section">
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)">
          <el-icon :size="24"><Document /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ pagination.total }}</span>
          <span class="stat-label">总需求数</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%)">
          <el-icon :size="24"><Check /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ analyzedCount }}</span>
          <span class="stat-label">AI已分析</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #e6a23c 0%, #ebb562 100%)">
          <el-icon :size="24"><Clock /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ processingCount }}</span>
          <span class="stat-label">处理中</span>
        </div>
      </div>
    </div>

    <!-- 需求列表 -->
    <div class="table-section">
      <el-table
        v-loading="loading"
        :data="requirementList"
        style="width: 100%"
        :header-cell-style="{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: '#fff', fontWeight: '600' }"
        :row-style="{ background: '#fafafa' }"
        stripe
      >
        <el-table-column type="index" label="序号" width="80" align="center">
          <template #default="{ $index }">
            <span class="index-tag">{{ $index + 1 + (pagination.page - 1) * pagination.pageSize }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="需求标题" min-width="250" show-overflow-tooltip>
          <template #default="{ row }">
            <div class="title-cell">
              <el-icon color="#667eea"><Document /></el-icon>
              <span>{{ row.title }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="source_type" label="来源类型" width="140">
          <template #default="{ row }">
            <el-tag v-if="row.source_type === 'file'" effect="light" type="success" round>
              <el-icon><Upload /></el-icon>
              文件上传
            </el-tag>
            <el-tag v-else-if="row.source_type === 'url'" effect="light" type="primary" round>
              <el-icon><Link /></el-icon>
              URL导入
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <div class="status-cell" v-if="row.status === 'processing'">
              <span class="status-dot processing"></span>
              处理中
            </div>
            <div class="status-cell" v-else-if="row.status === 'processed'">
              <span class="status-dot success"></span>
              已处理
            </div>
            <div class="status-cell" v-else-if="row.status === 'failed'">
              <span class="status-dot danger"></span>
              失败
            </div>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="ai_analyzed" label="AI分析" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.ai_analyzed === 1" type="success" effect="dark" round>
              <el-icon><Check /></el-icon>
              已分析
            </el-tag>
            <el-tag v-else type="warning" effect="plain" round>
              <el-icon><Clock /></el-icon>
              待分析
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            <span class="time-text">{{ row.created_at }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" link size="small" @click="handleView(row)">
                <el-icon><View /></el-icon>
                查看
              </el-button>
              <el-button type="danger" link size="small" @click="handleDelete(row)">
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页 -->
    <div class="pagination-section">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        background
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { requirementAPI } from '@/api/modules'
import { List, Plus, Search, RefreshRight, Document, Link, Check, Clock, Upload, View, Delete } from '@element-plus/icons-vue'

interface Requirement {
  id: number
  title: string
  source_type: string
  status: string
  ai_analyzed: number
  created_at: string
}

interface SearchForm {
  title: string
  sourceType: string
  status: string
}

interface Pagination {
  page: number
  pageSize: number
  total: number
}

const router = useRouter()
const loading = ref(false)
const requirementList = ref<Requirement[]>([])
const searchForm = ref<SearchForm>({
  title: '',
  sourceType: '',
  status: '',
})
const pagination = reactive<Pagination>({
  page: 1,
  pageSize: 10,
  total: 0,
})

// 计算统计数据
const analyzedCount = computed(() => {
  return requirementList.value.filter(r => r.ai_analyzed === 1).length
})

const processingCount = computed(() => {
  return requirementList.value.filter(r => r.status === 'processing').length
})

// 获取需求列表
const getRequirements = async () => {
  loading.value = true
  try {
    const response = await requirementAPI.getRequirements({
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
      status: searchForm.value.status || undefined,
    })

    requirementList.value = response.data || []
    pagination.total = response.total || response.data?.length || 0
  } catch (error) {
    console.error('获取需求列表失败:', error)
    ElMessage.error('获取需求列表失败')
  } finally {
    loading.value = false
  }
}

// 新增需求
const handleAddRequirement = () => {
  router.push('/requirements/add')
}

// 查看需求
const handleView = (row: Requirement) => {
  router.push(`/requirements/${row.id}`)
}

// 删除需求
const handleDelete = (row: Requirement) => {
  ElMessageBox.confirm('确定删除该需求吗？删除后相关测试点和用例也将被删除。', '提示', {
    type: 'warning',
    confirmButtonText: '确定删除',
    cancelButtonText: '取消',
  })
    .then(async () => {
      try {
        await requirementAPI.deleteRequirement(row.id)
        ElMessage.success('删除成功')
        getRequirements()
      } catch (error) {
        console.error('删除需求失败:', error)
        ElMessage.error('删除失败')
      }
    })
    .catch(() => {})
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  getRequirements()
}

// 重置
const handleReset = () => {
  searchForm.value = {
    title: '',
    sourceType: '',
    status: '',
  }
  handleSearch()
}

// 分页
const handleSizeChange = () => {
  getRequirements()
}

const handlePageChange = () => {
  getRequirements()
}

onMounted(() => {
  getRequirements()
})
</script>

<style scoped>
.requirement-list-container {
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

.add-btn {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  border: none;
  font-weight: 500;
}

/* 筛选区域 */
.filter-section {
  margin-bottom: 20px;
}

.filter-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
}

.form-item {
  margin-right: 16px;
  margin-bottom: 0;
}

.form-item :deep(.el-input__wrapper) {
  border-radius: 8px;
}

.form-item :deep(.el-select) {
  width: 160px;
}

.btn-group {
  display: flex;
  gap: 10px;
}

/* 统计卡片 */
.stats-section {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  flex: 1;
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
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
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

/* 表格区域 */
.table-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.index-tag {
  display: inline-block;
  width: 24px;
  height: 24px;
  line-height: 24px;
  text-align: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 50%;
  font-size: 12px;
}

.title-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-dot.processing {
  background: #e6a23c;
  animation: pulse 1.5s infinite;
}

.status-dot.success {
  background: #67c23a;
}

.status-dot.danger {
  background: #f56c6c;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.time-text {
  color: #909399;
  font-size: 13px;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

/* 分页 */
.pagination-section {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.pagination-section :deep(.el-pagination) {
  --el-pagination-bg-color: white;
  --el-pagination-border-radius: 8px;
}
</style>