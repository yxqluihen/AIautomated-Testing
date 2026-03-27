<template>
  <div class="testcase-list-container">
    <div class="page-header">
      <div class="header-left">
        <el-icon :size="28" color="#667eea"><Tickets /></el-icon>
        <h2>测试用例列表</h2>
      </div>
      <el-button type="primary" size="large" @click="handleRefresh" class="refresh-btn">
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
              prefix-icon="Search"
              size="large"
            />
          </el-form-item>
          <el-form-item label="用例名称" class="form-item">
            <el-input
              v-model="searchForm.caseName"
              placeholder="请输入用例名称"
              clearable
              size="large"
            />
          </el-form-item>
          <el-form-item label="状态" class="form-item">
            <el-select v-model="searchForm.status" placeholder="请选择状态" clearable size="large">
              <el-option label="草稿" value="draft" />
              <el-option label="已评审" value="reviewed" />
              <el-option label="已通过" value="approved" />
              <el-option label="已拒绝" value="rejected" />
            </el-select>
          </el-form-item>
          <el-form-item label="优先级" class="form-item">
            <el-select v-model="searchForm.priority" placeholder="请选择优先级" clearable size="large">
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
          <el-icon :size="24"><Tickets /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ pagination.total }}</span>
          <span class="stat-label">总用例数</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%)">
          <el-icon :size="24"><Check /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ approvedCount }}</span>
          <span class="stat-label">已通过</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #e6a23c 0%, #ebb562 100%)">
          <el-icon :size="24"><Clock /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ reviewedCount }}</span>
          <span class="stat-label">已评审</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%)">
          <el-icon :size="24"><Close /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ draftCount }}</span>
          <span class="stat-label">草稿</span>
        </div>
      </div>
    </div>

    <!-- 用例列表 -->
    <div class="table-section">
      <el-table
        v-loading="loading"
        :data="testCaseList"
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
            <div class="module-cell">
              <el-icon color="#667eea"><Folder /></el-icon>
              <span>{{ row.module }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="case_name" label="用例名称" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <div class="case-name-cell">
              <el-icon color="#667eea"><Document /></el-icon>
              <span>{{ row.case_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="steps" label="操作步骤" min-width="250" show-overflow-tooltip>
          <template #default="{ row }">
            <el-text :lines="2">{{ row.steps }}</el-text>
          </template>
        </el-table-column>
        <el-table-column prop="expected_result" label="预期结果" min-width="250" show-overflow-tooltip />
        <el-table-column prop="priority" label="优先级" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.priority === 'high'" type="danger" effect="dark" round>高</el-tag>
            <el-tag v-else-if="row.priority === 'medium'" type="warning" effect="dark" round>中</el-tag>
            <el-tag v-else type="info" effect="plain" round>低</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'draft'" type="info" effect="plain" round>
              <el-icon><Edit /></el-icon>
              草稿
            </el-tag>
            <el-tag v-else-if="row.status === 'reviewed'" type="success" effect="dark" round>
              <el-icon><View /></el-icon>
              已评审
            </el-tag>
            <el-tag v-else-if="row.status === 'approved'" type="primary" effect="dark" round>
              <el-icon><Check /></el-icon>
              已通过
            </el-tag>
            <el-tag v-else type="danger" effect="dark" round>
              <el-icon><Close /></el-icon>
              已拒绝
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_reviewed" label="是否评审" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.is_reviewed === 1" type="success" effect="dark" round>
              <el-icon><Check /></el-icon>
              已评审
            </el-tag>
            <el-tag v-else type="warning" effect="plain" round>
              <el-icon><Clock /></el-icon>
              待评审
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" link size="small" @click="handleView(row)">
                <el-icon><View /></el-icon>
                查看
              </el-button>
              <el-button type="primary" link size="small" @click="handleEdit(row)">
                <el-icon><Edit /></el-icon>
                编辑
              </el-button>
              <el-button v-if="row.status === 'draft'" type="warning" link size="small" @click="handleReview(row)">
                <el-icon><Check /></el-icon>
                评审
              </el-button>
              <el-button type="danger" link size="small" @click="handleDelete(row)">
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { testcaseAPI } from '@/api/modules'
import { Tickets, Refresh, Search, RefreshRight, Check, Clock, Close, Folder, Document, Edit, View, Delete } from '@element-plus/icons-vue'

interface TestCase {
  id: number
  module: string
  case_name: string
  steps: string
  expected_result: string
  priority: string
  status: string
  is_reviewed: number
}

interface SearchForm {
  module: string
  caseName: string
  status: string
  priority: string
}

interface Pagination {
  page: number
  pageSize: number
  total: number
}

const loading = ref(false)
const testCaseList = ref<TestCase[]>([])
const searchForm = ref<SearchForm>({
  module: '',
  caseName: '',
  status: '',
  priority: '',
})
const pagination = reactive<Pagination>({
  page: 1,
  pageSize: 10,
  total: 0,
})

// 计算统计数据
const approvedCount = computed(() => {
  return testCaseList.value.filter(tc => tc.status === 'approved').length
})

const reviewedCount = computed(() => {
  return testCaseList.value.filter(tc => tc.status === 'reviewed').length
})

const draftCount = computed(() => {
  return testCaseList.value.filter(tc => tc.status === 'draft').length
})

// 获取用例列表
const getTestCases = async () => {
  loading.value = true
  try {
    // 调用 API
    const response = await testcaseAPI.getTestCases({
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
      ...searchForm.value
    })

    testCaseList.value = response.data || []
    pagination.total = response.total || response.data?.length || 0
  } catch (error) {
    ElMessage.error('获取用例列表失败')
  } finally {
    loading.value = false
  }
}

// 查看用例
const handleView = (row: TestCase) => {
  // TODO: 跳转详情页
  ElMessage.info('查看用例')
}

// 编辑用例
const handleEdit = (row: TestCase) => {
  // TODO: 实现编辑逻辑
  ElMessage.info('编辑用例')
}

// 评审用例
const handleReview = async (row: TestCase) => {
  ElMessageBox.prompt('请输入评审意见', '用例评审', {
    confirmButtonText: '提交',
    cancelButtonText: '取消',
  })
    .then(async ({ value }) => {
      try {
        await testcaseAPI.updateTestCase(row.id, {
          is_reviewed: 1,
          reviewer: 'admin',
          status: 'reviewed',
          actual_result: value
        })
        ElMessage.success('评审成功')
        getTestCases()
      } catch (error) {
        ElMessage.error('评审失败')
      }
    })
    .catch(() => {})
}

// 删除用例
const handleDelete = async (row: TestCase) => {
  ElMessageBox.confirm('确定删除该用例吗？', '提示', {
    type: 'warning',
  })
    .then(async () => {
      try {
        await testcaseAPI.deleteTestCase(row.id)
        ElMessage.success('删除成功')
        getTestCases()
      } catch (error) {
        ElMessage.error('删除失败')
      }
    })
    .catch(() => {})
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  getTestCases()
}

// 重置
const handleReset = () => {
  searchForm.value = {
    module: '',
    caseName: '',
    status: '',
    priority: '',
  }
  handleSearch()
}

// 分页
const handleSizeChange = () => {
  getTestCases()
}

const handlePageChange = () => {
  getTestCases()
}

// 刷新
const handleRefresh = () => {
  getTestCases()
}

onMounted(() => {
  getTestCases()
})
</script>

<style scoped>
.testcase-list-container {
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

.refresh-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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

.module-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.case-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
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
