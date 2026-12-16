<template>
  <view class="cart-page">
    <view v-if="summary.items.length > 0">
      <view class="cart-list card">
        <view v-for="item in summary.items" :key="item.id" class="cart-item">
          <view class="check" @click="toggleSelect(item)">
            <text>{{ item.selected ? '✅' : '⬜' }}</text>
          </view>
          <image class="cover" :src="resolveAssetUrl(item.productImage)" mode="aspectFill" @click="goDetail(item.productId)" />
          <view class="info flex-1">
            <text class="name ellipsis">{{ item.productName }}</text>
            <view class="bottom flex-between">
              <view class="price">
                <text class="price-symbol">¥</text>
                <text class="price-value">{{ item.productPrice }}</text>
              </view>
              <view class="qty">
                <text class="qty-btn" @click="changeQty(item, -1)">−</text>
                <text class="qty-num">{{ item.quantity }}</text>
                <text class="qty-btn" @click="changeQty(item, 1)">+</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- 底部结算栏 -->
      <view class="bottom-bar">
        <view class="select-all" @click="toggleAll">
          <text>{{ allSelected ? '✅' : '⬜' }}</text>
          <text>全选</text>
        </view>
        <view class="total flex-1">
          <text class="text-muted">合计：</text>
          <text class="price-symbol">¥</text>
          <text class="price-value">{{ summary.selectedPrice.toFixed(2) }}</text>
        </view>
        <button class="btn-checkout" :disabled="summary.selectedCount === 0" @click="checkout">
          结算({{ summary.selectedCount }})
        </button>
      </view>
    </view>

    <view v-else class="empty-page">
      <text class="empty-icon">🛒</text>
      <text class="empty-text">购物车空空如也</text>
      <button class="btn-primary empty-btn" @click="goHome">去逛逛</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { cartApi } from '@/api'
import type { CartSummary, CartItem } from '@/api/types'
import { resolveAssetUrl } from '@/config'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const summary = ref<CartSummary>({ items: [], totalPrice: 0, totalCount: 0, selectedPrice: 0, selectedCount: 0 })

const allSelected = computed(() =>
  summary.value.items.length > 0 && summary.value.items.every((i) => i.selected)
)

async function load() {
  if (!auth.isLoggedIn) {
    summary.value = { items: [], totalPrice: 0, totalCount: 0, selectedPrice: 0, selectedCount: 0 }
    return
  }
  try {
    summary.value = await cartApi.summary()
  } catch { /* silent */ }
}

async function changeQty(item: CartItem, delta: number) {
  const newQty = item.quantity + delta
  if (newQty < 1) return removeItem(item)
  try {
    await cartApi.update(item.id, newQty)
    item.quantity = newQty
    await load()
  } catch { /* silent */ }
}

async function removeItem(item: CartItem) {
  uni.showModal({
    title: '提示',
    content: '确定删除该商品吗？',
    success: async (res) => {
      if (res.confirm) {
        await cartApi.remove(item.id)
        await load()
      }
    }
  })
}

async function toggleSelect(item: CartItem) {
  try {
    await cartApi.select([item.id], !item.selected)
    await load()
  } catch { /* silent */ }
}

async function toggleAll() {
  const ids = summary.value.items.map((i) => i.id as number)
  try {
    await cartApi.select(ids, !allSelected.value)
    await load()
  } catch { /* silent */ }
}

function checkout() {
  uni.navigateTo({ url: '/pages/checkout/index' })
}

function goDetail(id: string) {
  uni.navigateTo({ url: `/pages/product-detail/index?id=${id}` })
}

function goHome() {
  uni.switchTab({ url: '/pages/home/index' })
}

onMounted(async () => {
  if (!auth.isLoggedIn) {
    uni.showModal({
      title: '提示',
      content: '请先登录',
      success: (res) => {
        if (res.confirm) uni.navigateTo({ url: '/pages/login/index' })
      }
    })
    return
  }
  await load()
})
</script>

<style lang="scss" scoped>
.cart-page { padding: 24rpx; padding-bottom: 140rpx; }

.cart-list { padding: 0; }
.cart-item {
  display: flex;
  align-items: center;
  padding: 24rpx;
  border-bottom: 1rpx solid #f5f5f5;
  gap: 20rpx;
}
.cart-item:last-child { border-bottom: none; }
.check { font-size: 36rpx; }
.cover { width: 140rpx; height: 140rpx; border-radius: 8rpx; background: #f5f5f5; }
.info { min-width: 0; }
.name { display: block; font-size: 28rpx; margin-bottom: 16rpx; }
.bottom { }
.price { color: #ff4d4f; }
.price-symbol { font-size: 22rpx; }
.price-value { font-size: 32rpx; font-weight: 600; }
.qty {
  display: flex;
  align-items: center;
  background: #f5f5f5;
  border-radius: 8rpx;
}
.qty-btn {
  width: 48rpx; height: 48rpx;
  line-height: 48rpx;
  text-align: center;
  font-size: 32rpx;
  color: #666;
}
.qty-num { width: 60rpx; text-align: center; font-size: 28rpx; }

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
.select-all { display: flex; align-items: center; gap: 8rpx; font-size: 26rpx; padding-right: 24rpx; }
.total { display: flex; align-items: baseline; }
.price-symbol { font-size: 24rpx; color: #ff4d4f; }
.price-value { font-size: 40rpx; color: #ff4d4f; font-weight: 700; }
.btn-checkout {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
  border: none;
  border-radius: 40rpx;
  font-size: 28rpx;
  line-height: 72rpx;
  padding: 0 48rpx;
}

.empty-page {
  text-align: center;
  padding: 200rpx 60rpx;
}
.empty-icon { font-size: 120rpx; display: block; margin-bottom: 24rpx; }
.empty-text { display: block; font-size: 30rpx; color: #999; margin-bottom: 48rpx; }
.empty-btn { width: 280rpx; margin: 0 auto; }
</style>
