<template>
  <view class="checkout-page">
    <!-- 地址选择 -->
    <view class="section card" @click="selectAddress">
      <view v-if="selectedAddress" class="addr-row">
        <view class="addr-info flex-1">
          <view class="flex gap-16">
            <text class="addr-name">{{ selectedAddress.name }}</text>
            <text class="addr-phone">{{ selectedAddress.phone }}</text>
            <text v-if="selectedAddress.isDefault" class="default-tag">默认</text>
          </view>
          <text class="addr-detail text-muted">
            {{ selectedAddress.province }}{{ selectedAddress.city }}{{ selectedAddress.district }}
            {{ selectedAddress.detail }}
          </text>
        </view>
        <text class="arrow">›</text>
      </view>
      <view v-else class="addr-empty">
        <text class="text-muted">请选择收货地址</text>
        <text class="arrow">›</text>
      </view>
    </view>

    <!-- 商品清单 -->
    <view class="section card">
      <view v-for="item in items" :key="item.productId" class="item-row">
        <image class="cover" :src="resolveAssetUrl(item.productImage)" mode="aspectFill" />
        <view class="info flex-1">
          <text class="name ellipsis">{{ item.productName }}</text>
          <view class="flex-between">
            <text class="price">¥{{ item.price }}</text>
            <text class="qty">×{{ item.quantity }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 订单备注 -->
    <view class="section card">
      <view class="flex-between">
        <text>订单备注</text>
        <input v-model="remark" class="remark-input" placeholder="选填" />
      </view>
    </view>

    <!-- 金额明细 -->
    <view class="section card">
      <view class="amount-row flex-between">
        <text class="text-muted">商品金额</text>
        <text>¥{{ totalAmount }}</text>
      </view>
      <view class="amount-row flex-between">
        <text class="text-muted">运费</text>
        <text>免运费</text>
      </view>
      <view class="divider"></view>
      <view class="amount-row flex-between">
        <text class="font-bold">实付金额</text>
        <text class="price-total">¥{{ totalAmount }}</text>
      </view>
    </view>

    <!-- 底部提交 -->
    <view class="bottom-bar">
      <view class="flex-1 total-left">
        <text class="text-muted">合计：</text>
        <text class="price-symbol">¥</text>
        <text class="price-value">{{ totalAmount }}</text>
      </view>
      <button class="btn-submit" :disabled="!selectedAddress || submitting" @click="submitOrder">
        {{ submitting ? '提交中...' : '提交订单' }}
      </button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { orderApi, userApi, cartApi } from '@/api'
import type { Address, CartItem, OrderItem } from '@/api/types'
import { resolveAssetUrl } from '@/config'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const addresses = ref<Address[]>([])
const selectedAddress = ref<Address | null>(null)
const items = ref<OrderItem[] | CartItem[]>([])
const remark = ref('')
const submitting = ref(false)
const productId = ref('')
const quantity = ref(1)
const cartItemIds = ref<number[]>([])

const totalAmount = computed(() =>
  items.value.reduce((sum, it) => sum + it.price * it.quantity, 0).toFixed(2)
)

onLoad(async (options) => {
  if (!auth.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  // 解析参数
  if (options?.productId) {
    productId.value = options.productId
    quantity.value = parseInt(options.quantity || '1', 10)
  }
  await loadAddresses()
  await loadItems()
})

async function loadAddresses() {
  try {
    addresses.value = await userApi.addresses()
    selectedAddress.value = addresses.value.find((a) => a.isDefault) || addresses.value[0] || null
  } catch { /* silent */ }
}

async function loadItems() {
  try {
    if (productId.value) {
      // 立即购买模式
      const detail = await import('@/api').then((m) => m.productApi.detail(productId.value))
      items.value = [{
        productId: detail.id,
        productName: detail.name,
        productImage: detail.coverImage,
        price: detail.price,
        quantity: quantity.value
      }] as OrderItem[]
    } else {
      // 购物车模式
      const summary = await cartApi.summary()
      const selected = summary.items.filter((i) => i.selected)
      cartItemIds.value = selected.map((i) => i.id as number)
      items.value = selected.map((i) => ({
        productId: i.productId,
        productName: i.productName,
        productImage: i.productImage,
        price: i.productPrice,
        quantity: i.quantity
      }))
      if (items.value.length === 0) {
        uni.showToast({ title: '请在购物车选择商品', icon: 'none' })
        setTimeout(() => uni.switchTab({ url: '/pages/cart/index' }), 800)
      }
    }
  } catch { /* silent */ }
}

function selectAddress() {
  uni.showToast({ title: '地址管理开发中', icon: 'none' })
}

async function submitOrder() {
  if (!selectedAddress.value) {
    uni.showToast({ title: '请选择收货地址', icon: 'none' })
    return
  }
  if (items.value.length === 0) return
  submitting.value = true
  try {
    const payload: Record<string, unknown> = {
      addressId: selectedAddress.value.id,
      remark: remark.value || undefined
    }
    if (productId.value) {
      payload.productId = productId.value
      payload.quantity = quantity.value
    } else {
      payload.cartItemIds = cartItemIds.value
    }
    const order = await orderApi.create(payload as any)
    uni.showToast({ title: '下单成功', icon: 'success' })
    setTimeout(() => {
      uni.redirectTo({ url: `/pages/order-detail/index?id=${order.id}` })
    }, 600)
  } catch { /* request 层已处理 */ }
  submitting.value = false
}

onMounted(() => {})
</script>

<style lang="scss" scoped>
.checkout-page { padding: 24rpx; padding-bottom: 160rpx; }

.section { margin-bottom: 24rpx; }

.addr-row, .addr-empty {
  display: flex;
  align-items: center;
  padding: 24rpx 32rpx;
}
.arrow { font-size: 40rpx; color: #ccc; margin-left: 16rpx; }
.addr-name { font-size: 30rpx; font-weight: 600; }
.addr-phone { font-size: 28rpx; color: #666; }
.default-tag {
  font-size: 20rpx;
  background: #ff4d4f;
  color: #fff;
  padding: 2rpx 12rpx;
  border-radius: 4rpx;
}
.addr-detail { display: block; font-size: 26rpx; margin-top: 8rpx; }

.item-row {
  display: flex;
  padding: 20rpx 0;
  gap: 20rpx;
  border-bottom: 1rpx solid #f5f5f5;
}
.item-row:last-child { border-bottom: none; }
.cover { width: 120rpx; height: 120rpx; border-radius: 8rpx; background: #f5f5f5; }
.info { min-width: 0; }
.name { display: block; font-size: 28rpx; margin-bottom: 16rpx; }
.price { color: #ff4d4f; font-size: 28rpx; }
.qty { font-size: 26rpx; color: #666; }

.amount-row { padding: 12rpx 0; font-size: 28rpx; }
.divider { height: 1rpx; background: #eee; margin: 12rpx 0; }
.font-bold { font-weight: 600; }
.price-total { color: #ff4d4f; font-size: 36rpx; font-weight: 600; }

.bottom-bar {
  position: fixed;
  bottom: 0; left: 0; right: 0;
  height: 120rpx;
  background: #fff;
  display: flex;
  align-items: center;
  padding: 0 24rpx;
  border-top: 1rpx solid #eee;
}
.total-left { display: flex; align-items: baseline; }
.price-symbol { font-size: 24rpx; color: #ff4d4f; }
.price-value { font-size: 40rpx; color: #ff4d4f; font-weight: 700; }
.btn-submit {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
  border: none;
  border-radius: 40rpx;
  font-size: 30rpx;
  line-height: 72rpx;
  padding: 0 64rpx;
}

.gap-16 { display: flex; gap: 16rpx; }
</style>
