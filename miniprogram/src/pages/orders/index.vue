<template>
  <view class="orders-page">
    <!-- Tab 状态切换 -->
    <view class="tabs">
      <view
        v-for="t in tabs"
        :key="t.value"
        class="tab-item"
        :class="{ active: activeTab === t.value }"
        @click="switchTab(t.value)"
      >{{ t.label }}</view>
    </view>

    <!-- 订单列表 -->
    <view class="order-list">
      <view v-for="order in orders" :key="order.id" class="order-card card" @click="goDetail(order.id)">
        <view class="order-header flex-between">
          <text class="order-no text-muted">订单号：{{ order.id }}</text>
          <text class="order-status">{{ statusText(order.status) }}</text>
        </view>
        <view class="order-items">
          <view v-for="(it, i) in order.items.slice(0, 2)" :key="i" class="mini-item">
            <image class="mini-cover" :src="resolveAssetUrl(it.productImage)" mode="aspectFill" />
            <view class="mini-info flex-1">
              <text class="mini-name ellipsis">{{ it.productName }}</text>
              <text class="mini-price">¥{{ it.price }} × {{ it.quantity }}</text>
            </view>
          </view>
          <view v-if="order.items.length > 2" class="text-muted" style="font-size: 24rpx;">
            等 {{ order.items.length }} 件商品
          </view>
        </view>
        <view class="order-footer flex-between">
          <text class="text-muted">{{ order.createdAt?.slice(0, 16) }}</text>
          <view class="order-total">
            实付：<text class="price">¥{{ order.totalAmount }}</text>
          </view>
        </view>
        <view class="order-actions">
          <button v-if="order.status === 'UNPAID'" class="btn-action" @click.stop="pay(order)">去支付</button>
          <button v-if="order.status === 'UNPAID'" class="btn-action-ghost" @click.stop="cancel(order)">取消订单</button>
          <button v-if="order.status === 'SHIPPED'" class="btn-action" @click.stop="confirm(order)">确认收货</button>
          <button v-if="order.status === 'COMPLETED'" class="btn-action-ghost" @click.stop="afterSale(order)">申请售后</button>
        </view>
      </view>

      <view v-if="loading" class="loading">加载中...</view>
      <view v-else-if="orders.length === 0" class="empty">暂无订单</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { orderApi } from '@/api'
import type { Order } from '@/api/types'
import { resolveAssetUrl } from '@/config'

const tabs = [
  { label: '全部', value: '' },
  { label: '待付款', value: 'UNPAID' },
  { label: '待发货', value: 'PAID' },
  { label: '待收货', value: 'SHIPPED' },
  { label: '已完成', value: 'COMPLETED' }
]

const activeTab = ref('')
const orders = ref<Order[]>([])
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: 1, size: 20 }
    if (activeTab.value) params.status = activeTab.value
    const res = await orderApi.list(params)
    orders.value = (res as any)?.list || []
  } catch { /* silent */ }
  loading.value = false
}

function switchTab(v: string) {
  activeTab.value = v
  load()
}

function statusText(s: string) {
  const map: Record<string, string> = {
    UNPAID: '待付款',
    PAID: '待发货',
    SHIPPED: '待收货',
    COMPLETED: '已完成',
    CANCELLED: '已取消',
    REFUNDING: '退款中',
    REFUNDED: '已退款'
  }
  return map[s] || s
}

function goDetail(id: string) {
  uni.navigateTo({ url: `/pages/order-detail/index?id=${id}` })
}

async function pay(order: Order) {
  await orderApi.pay(order.id).catch(() => {})
  load()
}

async function cancel(order: Order) {
  uni.showModal({
    title: '确认取消',
    content: '确定取消该订单吗？',
    success: async (res) => {
      if (res.confirm) {
        await orderApi.cancel(order.id).catch(() => {})
        load()
      }
    }
  })
}

async function confirm(order: Order) {
  uni.showModal({
    title: '确认收货',
    content: '已收到商品？',
    success: async (res) => {
      if (res.confirm) {
        await orderApi.confirm(order.id).catch(() => {})
        load()
      }
    }
  })
}

function afterSale(order: Order) {
  uni.showToast({ title: '售后功能开发中', icon: 'none' })
}

onMounted(load)
</script>

<style lang="scss" scoped>
.orders-page { padding-bottom: 40rpx; }

.tabs {
  display: flex;
  background: #fff;
  border-bottom: 1rpx solid #eee;
  position: sticky;
  top: 0;
  z-index: 10;
}
.tab-item {
  flex: 1;
  text-align: center;
  padding: 28rpx 0;
  font-size: 28rpx;
  color: #666;
  border-bottom: 4rpx solid transparent;
}
.tab-item.active {
  color: #ff4d4f;
  font-weight: 600;
  border-bottom-color: #ff4d4f;
}

.order-list { padding: 24rpx; }
.order-card { padding: 28rpx; margin-bottom: 24rpx; }
.order-header { margin-bottom: 20rpx; }
.order-no { font-size: 24rpx; }
.order-status { font-size: 26rpx; color: #ff4d4f; font-weight: 500; }

.mini-item {
  display: flex;
  gap: 16rpx;
  padding: 10rpx 0;
}
.mini-cover { width: 100rpx; height: 100rpx; border-radius: 8rpx; background: #f5f5f5; }
.mini-info { min-width: 0; }
.mini-name { display: block; font-size: 26rpx; margin-bottom: 8rpx; }
.mini-price { font-size: 24rpx; color: #666; }

.order-footer { padding-top: 16rpx; border-top: 1rpx solid #f5f5f5; margin-top: 12rpx; }
.order-total { font-size: 26rpx; }
.price { color: #ff4d4f; font-weight: 600; font-size: 30rpx; }

.order-actions {
  display: flex;
  justify-content: flex-end;
  gap: 16rpx;
  margin-top: 20rpx;
}
.btn-action {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
  border: none;
  border-radius: 32rpx;
  font-size: 24rpx;
  line-height: 56rpx;
  padding: 0 28rpx;
  margin: 0;
}
.btn-action-ghost {
  background: #fff;
  color: #666;
  border: 1rpx solid #ddd;
  border-radius: 32rpx;
  font-size: 24rpx;
  line-height: 54rpx;
  padding: 0 28rpx;
  margin: 0;
}

.loading, .empty {
  text-align: center;
  padding: 120rpx;
  color: #999;
  font-size: 28rpx;
}
</style>
