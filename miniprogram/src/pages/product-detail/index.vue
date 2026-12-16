<template>
  <view class="detail-page" v-if="product">
    <!-- 轮播图 -->
    <swiper class="swiper" indicator-dots autoplay circular>
      <swiper-item v-for="(img, i) in images" :key="i">
        <image class="swiper-img" :src="resolveAssetUrl(img)" mode="aspectFill" />
      </swiper-item>
    </swiper>

    <!-- 商品基本信息 -->
    <view class="info card">
      <view class="price-row">
        <text class="price-symbol">¥</text>
        <text class="price-value">{{ product.price }}</text>
        <text v-if="product.originalPrice" class="price-origin">¥{{ product.originalPrice }}</text>
      </view>
      <text class="name">{{ product.name }}</text>
      <view class="meta flex-between">
        <text class="text-muted">{{ product.brandName || '' }} · {{ product.categoryName || '' }}</text>
        <text class="text-muted">已售 {{ product.sales || 0 }}</text>
      </view>
    </view>

    <!-- 商品描述 -->
    <view v-if="product.description" class="desc card">
      <view class="desc-title">商品描述</view>
      <text class="desc-text">{{ product.description }}</text>
    </view>

    <!-- 规格属性 -->
    <view v-if="attributes" class="attrs card">
      <view class="desc-title">规格参数</view>
      <view class="attr-row" v-for="(v, k) in attributes" :key="k">
        <text class="attr-key">{{ k }}</text>
        <text class="attr-val">{{ v }}</text>
      </view>
    </view>

    <!-- 底部操作栏 -->
    <view class="bottom-bar">
      <view class="bar-icons">
        <view class="bar-icon" @click="toggleFav">
          <text>{{ faved ? '❤️' : '🤍' }}</text>
          <text class="bar-icon-text">收藏</text>
        </view>
        <view class="bar-icon" @click="goCart">
          <text>🛒</text>
          <text class="bar-icon-text">购物车</text>
        </view>
        <view class="bar-icon" @click="goChat">
          <text>💬</text>
          <text class="bar-icon-text">AI导购</text>
        </view>
      </view>
      <view class="bar-btns">
        <button class="btn-cart" @click="addToCart">加入购物车</button>
        <button class="btn-buy" @click="buyNow">立即购买</button>
      </view>
    </view>
  </view>

  <view v-else-if="loading" class="loading-page">加载中...</view>
  <view v-else class="loading-page">商品不存在</view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { productApi, cartApi, userApi } from '@/api'
import type { Product } from '@/api/types'
import { resolveAssetUrl } from '@/config'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const product = ref<Product | null>(null)
const loading = ref(false)
const faved = ref(false)

const productId = ref('')

const images = computed(() => {
  if (!product.value) return []
  const list: string[] = []
  if (product.value.coverImage) list.push(product.value.coverImage)
  if (product.value.images?.length) {
    product.value.images.forEach((img) => {
      if (img.url) list.push(img.url)
    })
  }
  return list.length ? list : ['']
})

const attributes = computed(() => product.value?.attributes as Record<string, string> | null)

onLoad(async (options) => {
  if (!options?.id) {
    uni.showToast({ title: '参数错误', icon: 'none' })
    return
  }
  productId.value = options.id
  await loadDetail()
})

async function loadDetail() {
  loading.value = true
  try {
    product.value = await productApi.detail(productId.value)
  } catch {
    // silent
  } finally {
    loading.value = false
  }
}

async function toggleFav() {
  if (!auth.isLoggedIn) return goLogin()
  try {
    faved.value = await userApi.toggleFavorite(productId.value)
  } catch { /* silent */ }
}

async function addToCart() {
  if (!auth.isLoggedIn) return goLogin()
  try {
    await cartApi.add(productId.value, 1)
    uni.showToast({ title: '已加入购物车', icon: 'success' })
  } catch { /* request 层已处理 */ }
}

function buyNow() {
  if (!auth.isLoggedIn) return goLogin()
  uni.navigateTo({ url: `/pages/checkout/index?productId=${productId.value}&quantity=1` })
}

function goCart() {
  uni.switchTab({ url: '/pages/cart/index' })
}

function goChat() {
  uni.switchTab({ url: '/pages/chat/index' })
}

function goLogin() {
  uni.navigateTo({ url: '/pages/login/index' })
}
</script>

<style lang="scss" scoped>
.detail-page { padding-bottom: 140rpx; }

.swiper { width: 100%; height: 600rpx; background: #fff; }
.swiper-img { width: 100%; height: 100%; }

.info {
  margin: 24rpx;
  padding: 32rpx;
}
.price-row { margin-bottom: 12rpx; }
.price-symbol { font-size: 26rpx; color: #ff4d4f; font-weight: 600; }
.price-value { font-size: 52rpx; color: #ff4d4f; font-weight: 700; }
.price-origin {
  font-size: 26rpx;
  color: #bbb;
  text-decoration: line-through;
  margin-left: 16rpx;
}
.name {
  display: block;
  font-size: 34rpx;
  font-weight: 600;
  margin-bottom: 16rpx;
  line-height: 1.4;
}
.meta { font-size: 24rpx; }

.desc, .attrs { margin: 0 24rpx 24rpx; padding: 28rpx 32rpx; }
.desc-title { font-size: 30rpx; font-weight: 600; margin-bottom: 16rpx; }
.desc-text { font-size: 28rpx; color: #666; line-height: 1.6; }

.attr-row {
  display: flex;
  padding: 12rpx 0;
  border-bottom: 1rpx solid #f5f5f5;
  font-size: 26rpx;
}
.attr-row:last-child { border-bottom: none; }
.attr-key { width: 180rpx; color: #999; }
.attr-val { flex: 1; color: #333; }

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 120rpx;
  background: #fff;
  display: flex;
  align-items: center;
  padding: 0 24rpx;
  border-top: 1rpx solid #eee;
  z-index: 99;
}
.bar-icons { display: flex; gap: 32rpx; padding-right: 24rpx; }
.bar-icon {
  display: flex;
  flex-direction: column;
  align-items: center;
  font-size: 28rpx;
  gap: 2rpx;
}
.bar-icon-text { font-size: 20rpx; color: #666; }
.bar-btns { flex: 1; display: flex; gap: 12rpx; }
.btn-cart, .btn-buy {
  flex: 1;
  border: none;
  border-radius: 40rpx;
  font-size: 28rpx;
  line-height: 72rpx;
  padding: 0;
}
.btn-cart {
  background: #fff5f5;
  color: #ff4d4f;
}
.btn-buy {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
}

.loading-page {
  text-align: center;
  padding: 120rpx;
  color: #999;
  font-size: 28rpx;
}
</style>
