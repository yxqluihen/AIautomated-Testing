<template>
  <div class="testpoint-list-container">
    <div class="page-header">
      <div class="header-left">
        <el-icon :size="28" color="#667eea"><Aim /></el-icon>
        <h2>测试点列表</h2>
      </div>
      <el-button type="primary" size="large" @click="handleRefresh">
        <el-icon><Refresh /></el-icon>
        刷新
      </el-button>
    </div>

    <!-- 筛选条件 -->
    <div class="filter-section">
      <div class="filter-card">
        <el-form :inline="true" :model="searchForm" class="filter-form">
          <el-form-item label="测试模块" class="form-item">
            <el-input
              v-model="searchForm.module"
              placeholder="请输入模块"
              clearable
              size="large"
            />
          </el-form-item>
          <el-form-item label="测试点名称" class="form-item">
            <el-input
              v-model="searchForm.pointName"
              placeholder="请输入名称"
              clearable
              size="large"
            />
          </el-form-item>
          <el-form-item label="优先级" class="form-item">
            <el-select
              v-model="searchForm.priority"
              placeholder="请选择优先级"
              clearable
              size="large"
            >
              <el-option label="高" value="high" />
              <el-option label="中" value="medium" />
              <el-option label="低" value="low" />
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
          <el-icon :size="24"><Aim /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ pagination.total }}</span>
          <span class="stat-label">测试点总数</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%)">
          <el-icon :size="24"><Warning /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ highPriorityCount }}</span>
          <span class="stat-label">高优先级</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%)">
          <el-icon :size="24"><Check /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ analyzedCount }}</span>
          <span class="stat-label">已生成用例</span>
        </div>
      </div>
    </div>

    <!-- 测试点列表 -->
    <div class="table-section">
      <el-table
        v-loading="loading"
        :data="testPointList"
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
        <el-table-column prop="module" label="测试模块" width="150">
          <template #default="{ row }">
            <el-tag type="primary" effect="light" round>
              {{ row.module || '-' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="point_name" label="测试点名称" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <div class="point-name-cell">
              <el-icon color="#667eea"><Aim /></el-icon>
              <span>{{ row.point_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="测试点描述" min-width="250" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="desc-text">{{ row.description || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="point_type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.point_type === '功能'" type="primary" effect="light" round>功能</el-tag>
            <el-tag v-else-if="row.point_type === '性能'" type="warning" effect="light" round>性能</el-tag>
            <el-tag v-else-if="row.point_type === '安全'" type="danger" effect="light" round>安全</el-tag>
            <el-tag v-else type="info" effect="light" round>{{ row.point_type || '功能' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="100">
          <template #default="{ row }">
            <div class="priority-cell" v-if="row.priority === 'high'">
              <span class="priority-dot high"></span>
              <span class="priority-text">高</span>
            </div>
            <div class="priority-cell" v-else-if="row.priority === 'medium'">
              <span class="priority-dot medium"></span>
              <span class="priority-text">中</span>
            </div>
            <div class="priority-cell" v-else>
              <span class="priority-dot low"></span>
              <span class="priority-text">低</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'generated'" type="success" effect="dark" round>
              <el-icon><Check /></el-icon>
              已处理
            </el-tag>
            <el-tag v-else-if="row.status === 'analyzed'" type="primary" effect="plain" round>
              <el-icon><View /></el-icon>
              已分析
            </el-tag>
            <el-tag v-else-if="row.status === 'pending'" type="warning" effect="plain" round>
              <el-icon><Clock /></el-icon>
              待处理
            </el-tag>
            <el-tag v-else type="info" effect="plain" round>
              <el-icon><InfoFilled /></el-icon>
              {{ row.status || '未知' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" link size="small" @click="handleView(row)">
                <el-icon><View /></el-icon>
              </el-button>
              <el-button type="success" link size="small" @click="handleGenerateCase(row)">
                <el-icon><Document /></el-icon>
                生成用例
              </el-button>
              <el-button type="danger" link size="small" @click="handleDelete(row)">
                <el-icon><Delete /></el-icon>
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
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { testpointAPI, testcaseAPI } from '@/api/modules'
import { Aim, Refresh, Search, RefreshRight, Warning, Check, Clock, View, Document, Delete, InfoFilled } from '@element-plus/icons-vue'

interface TestPoint {
  id: number
  module: string
  point_name: string
  description: string
  point_type: string
  priority: string
  status: string
}

interface SearchForm {
  module: string
  pointName: string
  priority: string
}

interface Pagination {
  page: number
  pageSize: number
  total: number
}

const loading = ref(false)
const testPointList = ref<TestPoint[]>([])
const searchForm = ref<SearchForm>({
  module: '',
  pointName: '',
  priority: '',
})
const pagination = reactive<Pagination>({
  page: 1,
  pageSize: 10,
  total: 0,
})

// 计算统计数据
const highPriorityCount = ref(0)
const analyzedCount = ref(0)

// 获取测试点列表
const getTestPoints = async () => {
  loading.value = true
  try {
    const response: any = await testpointAPI.getTestPoints({
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
      module: searchForm.value.module || undefined,
      point_name: searchForm.value.pointName || undefined,
      priority: searchForm.value.priority || undefined,
    })

    testPointList.value = response.data || []
    pagination.total = response.total || 0
    highPriorityCount.value = response.high_priority_count || 0
    analyzedCount.value = response.generated_count || 0  // 使用后端返回的已生成用例总数
  } catch (error) {
    ElMessage.error('获取测试点列表失败')
  } finally {
    loading.value = false
  }
}

// 查看测试点
const handleView = (row: TestPoint) => {
  ElMessage.info('查看测试点')
}

// 生成测试用例
const handleGenerateCase = async (row: TestPoint) => {
  try {
    ElMessage.info('正在生成测试用例...')
    // 调用 API 生成测试用例
    const response: any = await testcaseAPI.generateTestCase(row.id)
    
    if (response.success) {
      ElMessage.success(`测试用例生成成功，共生成 ${response.data.testcase_count || 0} 条用例`)
      // 刷新列表
      getTestPoints()
    } else {
      ElMessage.error('测试用例生成失败')
    }
  } catch (error: any) {
    console.error('生成测试用例失败:', error)
    ElMessage.error(error?.response?.data?.detail || '生成测试用例失败')
  }
}

// 删除测试点
const handleDelete = (row: TestPoint) => {
  ElMessageBox.confirm('确定删除该测试点吗？', '提示', {
    type: 'warning',
    confirmButtonText: '确定删除',
    cancelButtonText: '取消',
  })
    .then(async () => {
      try {
        await testpointAPI.deleteTestPoint(row.id)
        ElMessage.success('删除成功')
        getTestPoints()
      } catch (error) {
        ElMessage.error('删除失败')
      }
    })
    .catch(() => {})
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  getTestPoints()
}

// 重置
const handleReset = () => {
  searchForm.value = {
    module: '',
    pointName: '',
    priority: '',
  }
  handleSearch()
}

// 分页
const handleSizeChange = () => {
  getTestPoints()
}

const handlePageChange = () => {
  getTestPoints()
}

// 刷新
const handleRefresh = () => {
  getTestPoints()
}

onMounted(() => {
  getTestPoints()
})
</script>

<style scoped>
.testpoint-list-container {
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
  width: 140px;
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

.point-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
  color: #303133;
}

.desc-text {
  color: #909399;
  font-size: 13px;
}

.priority-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}

.priority-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.priority-dot.high {
  background: #f56c6c;
}

.priority-dot.medium {
  background: #e6a23c;
}

.priority-dot.low {
  background: #909399;
}

.priority-text {
  font-weight: 500;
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