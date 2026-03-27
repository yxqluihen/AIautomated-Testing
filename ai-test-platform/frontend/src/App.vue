<template>
  <div id="app">
    <el-container style="height: 100vh">
      <!-- 头部 -->
      <el-header>
        <div class="header-content">
          <div class="logo">
            <el-icon size="32" color="#409eff"><Menu /></el-icon>
            <span>AI自动化测试平台</span>
          </div>
          <el-menu
            :default-active="activeMenu"
            mode="horizontal"
            @select="handleMenuSelect"
            router
          >
            <el-menu-item index="/">首页</el-menu-item>
            <el-sub-menu index="requirement">
              <template #title>需求管理</template>
              <el-menu-item index="/requirements">需求列表</el-menu-item>
              <el-menu-item index="/requirements/add">新增需求</el-menu-item>
            </el-sub-menu>
            <el-sub-menu index="testpoint">
              <template #title>测试点分析</template>
              <el-menu-item index="/testpoints">测试点列表</el-menu-item>
            </el-sub-menu>
            <el-sub-menu index="testcase">
              <template #title>测试用例</template>
              <el-menu-item index="/testcases">用例列表</el-menu-item>
            </el-sub-menu>
          </el-menu>
          <div class="user-info">
            <el-dropdown>
              <span class="user-name">
                管理员
                <el-icon><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item>个人中心</el-dropdown-item>
                  <el-dropdown-item divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </el-header>

      <!-- 主体内容 -->
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const activeMenu = computed(() => {
  const path = route.path
  if (path === '/') return '/'
  if (path.startsWith('/requirements')) return 'requirement'
  if (path.startsWith('/testpoints')) return 'testpoint'
  if (path.startsWith('/testcases')) return 'testcase'
  return '/'
})

const handleMenuSelect = (index: string) => {
  activeMenu.value = index
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  overflow-x: hidden;
  height: 100%;
}

#app {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB',
    'Microsoft YaHei', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

el-header {
  background: #409eff;
  color: white;
  padding: 0;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: bold;
}

.el-menu--horizontal {
  border-bottom: none !important;
  flex: 1;
  margin: 0 20px;
}

.user-info {
  display: flex;
  align-items: center;
}

.user-name {
  display: flex;
  align-items: center;
  gap: 5px;
  cursor: pointer;
  font-size: 14px;
}
</style>
