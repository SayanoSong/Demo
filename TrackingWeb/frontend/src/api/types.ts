export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export interface TrackingItem {
  id: string
  name: string
  status: 'pending' | 'in-progress' | 'completed'
  createdAt: string
  updatedAt: string
}

export interface OrderItem {
  id: string
  name: string
  description: string
  quantity: number
  company: string
  unitPrice: number
  total: number
  image: string
}

export interface CustomerInfo {
  name: string
  phone: string
  email: string
  address: string
}

export interface TrackingTimeline {
  timestamp: string
  status: string
  color: string
}

export interface TrackingInfo {
  trackingNumber: string
  company: string
  status: string
  estimatedDelivery: string
  timeline: TrackingTimeline[]
}

export interface OrderDetails {
  orderNumber: string
  items: OrderItem[]
  subtotal: number
  gst: number
  shipmentFee: number
  total: number
  customer: CustomerInfo
  tracking: TrackingInfo
}
