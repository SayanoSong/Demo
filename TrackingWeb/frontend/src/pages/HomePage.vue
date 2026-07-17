<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { orderApi } from '@/api/tracking'
import type { TrackingTimeline } from '@/api/types'

const searchQuery = ref('PO-20251130-00073')

const orderNumber = ref('')

const orderItems = ref([])
const orderSubtotal = ref(0)
const orderGst = ref(0)
const orderShipmentFee = ref(0)
const orderTotal = ref(0)

const customerInfo = ref({
  name: '',
  phone: '',
  email: '',
  address: ''
})

const trackingInfo = ref({
  trackingNumber: '',
  company: '',
  status: '',
  estimatedDelivery: ''
})

const trackingTimeline = ref<TrackingTimeline[]>([])

const loading = ref(false)

const processTrackingData = (apiResponse: any) => {
  console.log('[Tracking] Processing Australia Post API response')

  if (!apiResponse?.tracking_results?.[0]) {
    console.warn('[Tracking] No tracking results found')
    return
  }

  const result = apiResponse.tracking_results[0]
  const trackableItem = result.trackable_items?.[0]

  if (!trackableItem) {
    console.warn('[Tracking] No trackable items found')
    return
  }

  trackingInfo.value = {
    trackingNumber: result.tracking_id,
    company: 'Australia Post',
    status: result.status,
    estimatedDelivery:
      result.status === 'Delivered' ? 'Delivered' : 'In Transit'
  }

  const timelineMap = new Map<string, TrackingTimeline>()

  if (trackableItem.events) {
    trackableItem.events.forEach((event: any) => {
      const date = new Date(event.date)
      const formattedDate = date.toLocaleString('en-AU', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })

      let color = '#E6A23C'
      if (event.description === 'Delivered') {
        color = '#67C23A'
      } else if (event.description.includes('transit')) {
        color = '#E6A23C'
      } else if (
        event.description.includes('processed') ||
        event.description.includes('Received')
      ) {
        color = '#409EFF'
      }

      const key = `${formattedDate}-${event.description}`
      if (!timelineMap.has(key)) {
        timelineMap.set(key, {
          timestamp: formattedDate,
          status: `${event.description} - ${event.location}`,
          color: color
        })
      }
    })
  }

  trackingTimeline.value = Array.from(timelineMap.values()).reverse()

  console.log('[Tracking] Processed timeline:', trackingTimeline.value)
}

const fetchOrderData = async (orderNumberParam?: string) => {
  loading.value = true
  try {
    const response = await orderApi.getDetails(
      orderNumberParam || searchQuery.value
    )
    const data = response.data

    orderNumber.value = data.orderNumber
    orderItems.value = data.items
    orderSubtotal.value = data.subtotal
    orderGst.value = data.gst
    orderShipmentFee.value = data.shipmentFee
    orderTotal.value = data.total
    customerInfo.value = data.customer

    const trackingData = data.tracking.trackingData
    console.log('[Tracking] Tracking data from order response:', trackingData)

    if (trackingData) {
      processTrackingData(trackingData)
    } else {
      console.warn('[Tracking] No tracking data available')
    }
  } catch (error) {
    console.error('Failed to fetch order details:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  if (!searchQuery.value.trim()) {
    console.warn('[Search] Please enter an order number')
    return
  }
  console.log('[Search] Searching for order:', searchQuery.value)
  fetchOrderData(searchQuery.value)
}

onMounted(() => {
  fetchOrderData(searchQuery.value)
})
</script>

<template>
  <div class="home-page" v-loading="loading">
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">Order Details</h1>
        <p class="order-number">Order Number: {{ orderNumber }}</p>
      </div>
      <div class="search-box">
        <el-input
          v-model="searchQuery"
          placeholder="Enter Order Number (e.g., PO-20251130-00072)"
          clearable
          @keyup.enter="handleSearch"
          class="search-input"
        >
          <template #append>
            <el-button @click="handleSearch" :icon="'Search'">Search</el-button>
          </template>
        </el-input>
      </div>
    </div>

    <div class="main-content">
      <div class="left-section">
        <el-card class="order-details-card" shadow="hover">
          <template #header>
            <div class="card-title">Order Details</div>
          </template>
          <el-table :data="orderItems" class="order-table" :show-header="true">
            <el-table-column label="Image" width="80">
              <template #default="{ row }">
                <img :src="row.image" :alt="row.name" class="item-image" />
              </template>
            </el-table-column>
            <el-table-column prop="id" label="SKU" width="160" />
            <el-table-column label="Item Details" min-width="200">
              <template #default="{ row }">
                <div class="item-details">
                  <div class="item-name">{{ row.name }}</div>
                  <div class="item-description">{{ row.description }}</div>
                </div>
              </template>
            </el-table-column>
            <el-table-column
              prop="quantity"
              label="Qty"
              align="center"
              width="80"
            />
            <el-table-column prop="company" label="Type" width="120" />
            <el-table-column
              prop="unitPrice"
              label="Unit Price"
              align="right"
              width="110"
            >
              <template #default="{ row }">
                ${{ row.unitPrice.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column
              prop="total"
              label="Line Total"
              align="right"
              width="110"
            >
              <template #default="{ row }">
                ${{ row.total.toFixed(2) }}
              </template>
            </el-table-column>
          </el-table>
          <div class="order-summary">
            <div class="summary-row">
              <span class="summary-label">Subtotal:</span>
              <span class="summary-value">${{ orderSubtotal.toFixed(2) }}</span>
            </div>
            <div class="summary-row">
              <span class="summary-label">GST (10%):</span>
              <span class="summary-value">${{ orderGst.toFixed(2) }}</span>
            </div>
            <div class="summary-row">
              <span class="summary-label">Shipment Fee:</span>
              <span class="summary-value"
                >${{ orderShipmentFee.toFixed(2) }}</span
              >
            </div>
            <div class="summary-row total-row">
              <span class="total-label">Total:</span>
              <span class="total-amount">${{ orderTotal.toFixed(2) }}</span>
            </div>
          </div>
        </el-card>

        <el-card class="customer-info-card" shadow="hover">
          <template #header>
            <div class="card-title">Customer Information</div>
          </template>
          <div class="info-list">
            <div class="info-item">
              <span class="info-label">Name:</span>
              <span class="info-value">{{ customerInfo.name }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Phone:</span>
              <span class="info-value">{{ customerInfo.phone }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Email:</span>
              <span class="info-value">{{ customerInfo.email }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Address:</span>
              <span class="info-value">{{ customerInfo.address }}</span>
            </div>
          </div>
        </el-card>
      </div>

      <el-card class="tracking-card" shadow="hover">
        <template #header>
          <div class="card-title">Shipping Information</div>
        </template>
        <div class="tracking-content">
          <div class="tracking-item">
            <div class="tracking-label">Tracking Number:</div>
            <div class="tracking-value tracking-number">
              {{ trackingInfo.trackingNumber }}
            </div>
          </div>
          <div class="tracking-item">
            <div class="tracking-label">Shipping Company:</div>
            <div class="tracking-value">{{ trackingInfo.company }}</div>
          </div>
          <div class="tracking-item">
            <div class="tracking-label">Current Status:</div>
            <el-tag
              :type="
                trackingInfo.status === 'Delivered' ? 'success' : 'warning'
              "
              size="large"
              class="status-tag"
            >
              {{ trackingInfo.status }}
            </el-tag>
          </div>
          <div class="tracking-item">
            <div class="tracking-label">Estimated Delivery:</div>
            <div class="tracking-value">
              {{ trackingInfo.estimatedDelivery }}
            </div>
          </div>

          <el-divider />
          <div class="tracking-timeline">
            <el-timeline>
              <el-timeline-item
                v-for="item in trackingTimeline"
                :key="item.timestamp"
                :timestamp="item.timestamp"
                :color="item.color"
              >
                {{ item.status }}
              </el-timeline-item>
            </el-timeline>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.home-page {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  gap: 20px;
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.order-number {
  font-size: 16px;
  color: #606266;
  margin: 0;
  font-weight: 500;
}

.search-box {
  width: 400px;
}

.search-input {
  width: 100%;
}

.main-content {
  display: flex;
  gap: 20px;
}

.left-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
  width: 50%;
}

:deep(.el-card__header) {
  padding: 16px 20px;
  background-color: #fafafa;
  border-bottom: 1px solid #ebeef5;
}

:deep(.el-card__body) {
  padding: 20px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.order-details-card {
  flex: 1;
}

.order-table {
  margin-bottom: 0;
}

:deep(.order-table .el-table__header-wrapper) {
  background-color: #f5f7fa;
}
:deep(.order-table .cell) {
  padding: 0;
}
:deep(.order-table th) {
  background-color: #fafafa;
  font-weight: 600;
  color: #606266;
}

.item-image {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid #e4e7ed;
}

.item-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.item-name {
  font-weight: 500;
  color: #303133;
}

.item-description {
  font-size: 12px;
  color: #909399;
  line-height: 1.4;
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.order-summary {
  padding: 16px;
  margin-top: 0;
  background-color: #f0f2f5;
  border-top: 2px solid #e4e7ed;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 0;
}

.summary-label {
  font-size: 14px;
  color: #606266;
}

.summary-value {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.total-row {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #e4e7ed;
}

.total-label {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.total-amount {
  font-size: 20px;
  font-weight: 700;
  color: #409eff;
}

.customer-info-card {
  flex: 0 0 auto;
}

.info-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-item {
  display: flex;
  align-items: flex-start;
}

.info-label {
  min-width: 80px;
  font-weight: 600;
  color: #606266;
}

.info-value {
  flex: 1;
  color: #303133;
  line-height: 1.6;
}

.tracking-card {
  height: fit-content;
  position: sticky;
  top: 20px;
  width: 50%;
}

.tracking-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.tracking-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.tracking-label {
  font-size: 13px;
  color: #909399;
  font-weight: 500;
}

.tracking-value {
  font-size: 15px;
  color: #303133;
  font-weight: 500;
}

.tracking-number {
  font-family: 'Courier New', monospace;
  font-size: 14px;
  color: #409eff;
  background-color: #ecf5ff;
  padding: 6px 12px;
  border-radius: 4px;
  display: inline-block;
}

.status-tag {
  align-self: flex-start;
  font-size: 14px;
  padding: 8px 16px;
}

.tracking-timeline {
  margin-top: 10px;
}

:deep(.el-timeline-item__timestamp) {
  font-size: 12px;
  color: #909399;
}

@media (max-width: 1024px) {
  .main-content {
    grid-template-columns: 1fr;
  }

  .tracking-card {
    position: static;
  }
}

@media (max-width: 768px) {
  .home-page {
    padding: 16px;
  }

  .page-title {
    font-size: 22px;
  }

  .order-number {
    font-size: 14px;
  }

  :deep(.el-card__body) {
    padding: 16px;
  }

  :deep(.order-table) {
    font-size: 13px;
  }

  .info-item {
    flex-direction: column;
    gap: 4px;
  }

  .info-label {
    min-width: auto;
  }
}
</style>
