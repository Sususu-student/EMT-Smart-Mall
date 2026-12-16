<template>
  <view class="detail-page" v-if="order">
    <!-- 订单状态 -->
    <view class="status-bar">
      <text class="status-icon">📦</text>
      <view>
        <text class="status-text">{{ statusText(order.status) }}</text>
        <text class="status-desc text-muted" v-if="order.status === 'SHIPPED'">
          {{ order.carrier }} {{ order.trackingNo }}
        </text>
      </view>
    </view>

    <!-- 收货地址 -->
    <view class="addr card">
      <text class="addr-icon">📍</text>
      <view class="flex-1">
        <view class="flex gap-16">
          <text class="addr-name">{{ order.address?.name }}</text>
          <text class="addr-phone">{{ order.address?.phone }}</text>
        </view>
        <text class="addr-detail text-muted">
          {{ order.address?.province }}{{ order.address?.city }}{{ order.address?.district }}
          {{ order.address?.detail }}
        </text>
      </view>
    </view>

    <!-- 商品清单 -->
    <view class="card">
      <view v-for="(it, i) in order.items" :key="i" class="item-row">
        <image class="cover" :src="resolveAssetUrl(it.productImage)" mode="aspectFill" />
        <view class="info flex-1">
          <text class="name ellipsis">{{ it.productName }}</text>
          <view class="flex-between bottom">
            <text class="price">¥{{ it.price }}</text>
            <text class="qty">×{{ it.quantity }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 金额明细 -->
    <view class="card">
      <view class="amount-row flex-between">
        <text class="text-muted">商品金额</text>
        <text>¥{{ order.totalAmount }}</text>
      </view>
      <view class="amount-row flex-between">
        <text class="text-muted">运费</text>
        <text>免运费</text>
      </view>
      <view class="divider"></view>
      <view class="amount-row flex-between">
        <text class="font-bold">实付</text>
        <text class="price-total">¥{{ order.payAmount || order.totalAmount }}</text>
      </view>
    </view>

    <!-- 订单信息 -->
    <view class="card">
      <view class="info-row flex-between"><text class="text-muted">订单号</text><text>{{ order.id }}</text></view>
      <view class="info-row flex-between"><text class="text-muted">下单时间</text><text>{{ order.createdAt }}</text></view>
      <view class="info-row flex-between" v-if="order.paidAt"><text class="text-muted">支付时间</text><text>{{ order.paidAt }}</text></view>
      <view class="info-row flex-between" v-if="order.remark"><text class="text-muted">备注</text><text>{{ order.remark }}</text></view>
    </view>

    <!-- 底部操作 -->
    <view class="bottom-bar">
      <button v-if="order.status === 'UNPAID'" class="btn-primary" @click="pay">去支付</button>
      <button v-if="order.status === 'SHIPPED'" class="btn-primary" @click="confirm">确认收货</button>
      <button v-if="order.status === 'COMPLETED'" class="btn-primary" @click="rebuy">再次购买</button>
    </view>
  </view>

  <view v-else class="loading-page">{{ loading ? '加载中...' : '订单不存在' }}</view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { orderApi } from '@/api'
import type { Order } from '@/api/types'
import { resolveAssetUrl } from '@/config'

const order = ref<Order | null>(null)
const loading = ref(false)
const orderId = ref('')

onLoad(async (options) => {
  if (!options?.id) return
  orderId.value = options.id
  await load()
})

async function load() {
  loading.value = true
  try {
    order.value = await orderApi.detail(orderId.value)
  } catch { /* silent */ }
  loading.value = false
}

function statusText(s: string) {
  const map: Record<string, string> = {
    UNPAID: '等待付款',
    PAID: '等待发货',
    SHIPPED: '等待收货',
    COMPLETED: '已完成',
    CANCELLED: '已取消',
    REFUNDING: '退款中',
    REFUNDED: '已退款'
  }
  return map[s] || s
}

async function pay() {
  await orderApi.pay(orderId.value)
  load()
}

async function confirm() {
  uni.showModal({
    title: '确认收货',
    content: '已收到商品？',
    success: async (res) => {
      if (res.confirm) {
        await orderApi.confirm(orderId.value)
        load()
      }
    }
  })
}

function rebuy() {
  if (order.value?.items?.[0]) {
    uni.navigateTo({ url: `/pages/product-detail/index?id=${order.value.items[0].productId}` })
  }
}

onMounted(() => {})
</script>

<style lang="scss" scoped>
.detail-page { padding-bottom: 160rpx; }

.status-bar {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
  padding: 48rpx 32rpx;
  display: flex;
  align-items: center;
  gap: 20rpx;
}
.status-icon { font-size: 64rpx; }
.status-text { display: block; font-size: 36rpx; font-weight: 600; }
.status-desc { display: block; font-size: 24rpx; margin-top: 8rpx; opacity: 0.85; }

.addr {
  margin: 24rpx;
  display: flex;
  align-items: center;
  gap: 16rpx;
}
.addr-icon { font-size: 40rpx; }
.addr-name { font-size: 30rpx; font-weight: 500; }
.addr-phone { font-size: 28rpx; color: #666; }
.addr-detail { display: block; font-size: 26rpx; margin-top: 8rpx; }

.item-row {
  display: flex;
  padding: 20rpx 0;
  gap: 20rpx;
  border-bottom: 1rpx solid #f5f5f5;
}
.item-row:last-child { border-bottom: none; }
.cover { width: 140rpx; height: 140rpx; border-radius: 8rpx; background: #f5f5f5; }
.name { display: block; font-size: 28rpx; margin-bottom: 20rpx; }
.price { color: #ff4d4f; font-size: 28rpx; }
.qty { font-size: 26rpx; color: #666; }
.bottom { margin-top: 12rpx; }

.amount-row, .info-row { padding: 12rpx 0; font-size: 28rpx; }
.divider { height: 1rpx; background: #eee; margin: 12rpx 0; }
.font-bold { font-weight: 600; }
.price-total { color: #ff4d4f; font-size: 36rpx; font-weight: 600; }

.bottom-bar {
  position: fixed;
  bottom: 0; left: 0; right: 0;
  padding: 24rpx 48rpx;
  background: #fff;
  border-top: 1rpx solid #eee;
}

.gap-16 { display: flex; gap: 16rpx; }

.loading-page { text-align: center; padding: 200rpx; color: #999; font-size: 28rpx; }
</style>
