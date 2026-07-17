import apiClient from './index'
import type { ApiResponse, TrackingItem, OrderDetails } from './types'

export const orderApi = {
  getDetails: (orderNumber: string): Promise<ApiResponse<OrderDetails>> => {
    return apiClient.get('/order/details', { params: { orderNumber } })
  }
}

export const trackingApi = {
  getTracking: async (trackingIds: string | string[]): Promise<any> => {
    const id = Array.isArray(trackingIds) ? trackingIds[0] : trackingIds

    const response = await apiClient.get(`/tracking/${id}`)
    const data = response.data

    console.log('[Australia Post Tracking Response]:', data)
    return data
  }
}
