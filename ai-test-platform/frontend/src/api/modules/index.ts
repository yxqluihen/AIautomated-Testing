import service from '../request'

// 需求相关 API
export const requirementAPI = {
  getRequirements: (params: any) => service.get('/requirements/', { params }),
  getRequirement: (id: number) => service.get(`/requirements/${id}`),
  importFile: (formData: FormData) => service.post('/requirements/import/file', formData),
  importUrl: (url: string) => {
    const formData = new FormData()
    formData.append('url', url)
    return service.post('/requirements/import/url', formData)
  },
  updateRequirement: (id: number, data: any) => service.put(`/requirements/${id}`, data),
  deleteRequirement: (id: number) => service.delete(`/requirements/${id}`),
}

// 测试点相关 API
export const testpointAPI = {
  getTestPoints: (params: any) => service.get('/testpoints/', { params }),
  getTestPoint: (id: number) => service.get(`/testpoints/${id}`),
  analyzeRequirement: (requirementId: number) => service.post(`/testpoints/analyze/${requirementId}`),
  batchCreate: (data: any) => service.post('/testpoints/batch', data),
  updateTestPoint: (id: number, data: any) => service.put(`/testpoints/${id}`, data),
  deleteTestPoint: (id: number) => service.delete(`/testpoints/${id}`),
  exportXmind: (requirementId: number) => service.get(`/testpoints/export/xmind/${requirementId}`),
}

// 测试用例相关 API
export const testcaseAPI = {
  getTestCases: (params: any) => service.get('/testcases/', { params }),
  getTestCase: (id: number) => service.get(`/testcases/${id}`),
  generateTestCase: (testPointId: number) => service.post(`/testcases/ai/generate/${testPointId}`),
  batchCreate: (data: any) => service.post('/testcases/batch', data),
  createTestCase: (data: any) => service.post('/testcases', data),
  updateTestCase: (id: number, data: any) => service.put(`/testcases/${id}`, data),
  deleteTestCase: (id: number) => service.delete(`/testcases/${id}`),
}
