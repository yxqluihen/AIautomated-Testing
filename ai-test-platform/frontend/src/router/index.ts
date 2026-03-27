import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
  },
  {
    path: '/requirements',
    name: 'RequirementList',
    component: () => import('@/views/requirement/RequirementList.vue'),
  },
  {
    path: '/requirements/add',
    name: 'RequirementAdd',
    component: () => import('@/views/requirement/RequirementAdd.vue'),
  },
  {
    path: '/requirements/:id',
    name: 'RequirementDetail',
    component: () => import('@/views/requirement/RequirementDetail.vue'),
    props: true,
  },
  {
    path: '/testpoints',
    name: 'TestPointList',
    component: () => import('@/views/testpoint/TestPointList.vue'),
  },
  {
    path: '/testcases',
    name: 'TestCaseList',
    component: () => import('@/views/testcase/TestCaseList.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
