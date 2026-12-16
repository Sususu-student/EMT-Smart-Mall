<template>
  <view class="home-page">
    <!-- 顶部搜索栏 -->
    <view class="search-bar card">
      <text class="icon">🔍</text>
      <input class="search-input" placeholder="搜索商品、品牌..." @confirm="goSearch" />
      <text class="search-btn" @click="goSearch">搜索</text>
    </view>

    <!-- AI 导购入口 -->
    <view class="ai-banner" @click="goChat">
      <view class="ai-left">
        <text class="ai-emoji">🤖</text>
        <view>
          <text class="ai-title">AI 智能导购</text>
          <text class="ai-sub">不知道买什么？让 AI 帮你选</text>
        </view>
      </view>
      <text class="ai-arrow">›</text>
    </view>

    <!-- 分类导航 -->
    <view class="section">
      <view class="section-header flex-between">
        <text class="section-title">全部分类</text>
      </view>
      <view class="categories card">
        <view v-for="cat in categories" :key="cat.id" class="cat-item" @click="goCategory(cat)">
          <view class="cat-icon">{{ cat.icon || '📦' }}</view>
          <text class="cat-name">{{ cat.name }}</text>
        </view>
        <view v-if="categories.length === 0" class="empty">加载中...</view>
      </view>
    </view>

    <!-- 热门商品 -->
    <view class="section">
      <view class="section-header flex-between">
        <text class="section-title">热门推荐</text>
        <text class="section-more" @click="goProducts">查看更多 ›</text>
      </view>
      <view class="product-list">
        <view
          v-for="p in products"
          :key="p.id"
          class="product-card card"
          @click="goDetail(p.id)"
        >
          <image class="product-cover" :src="resolveAssetUrl(p.coverImage)" mode="aspectFill" />
          <view class="product-info">
            <text class="product-name ellipsis">{{ p.name }}</text>
            <text class="product-desc ellipsis text-muted">{{ p.description }}</text>
            <view class="product-footer flex-between">
              <view class="price">
                <text class="price-symbol">¥</text>
                <text class="price-value">{{ p.price }}</text>
              </view>
              <text class="sales text-muted">{{ p.sales || 0 }}人付款</text>
            </view>
          </view>
        </view>
        <view v-if="loading" class="loading">加载中...</view>
        <view v-if="!loading && products.length === 0" class="empty">暂无商品</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { productApi } from '@/api'
import type { Product, Category } from '@/api/types'
import { resolveAssetUrl } from '@/config'

const products = ref<Product[]>([])
const categories = ref<Category[]>([])
const loading = ref(false)

async function loadData() {
  loading.value = true
  try {
    const [catRes, prodRes] = await Promise.all([
      productApi.categories().catch(() => []),
      productApi.list({ page: 1, size: 10, sort: 'sales' }).catch(() => null)
    ])
    categories.value = catRes as Category[]
    products.value = (prodRes as any)?.list || []
  } catch {
    // silent
  } finally {
    loading.value = false
  }
}

onMounted(loadData)

function goDetail(id: string) {
  uni.navigateTo({ url: `/pages/product-detail/index?id=${id}` })
}

function goProducts() {
  uni.switchTab({ url: '/pages/products/index' })
}

function goCategory(cat: Category) {
  uni.navigateTo({ url: `/pages/products/index?categoryId=${cat.id}` })
}

function goSearch() {
  uni.navigateTo({ url: '/pages/search/index' })
}

function goChat() {
  uni.switchTab({ url: '/pages/chat/index' })
}

// 下拉刷新
onMounted(() => {
  // #ifdef MP-WEIXIN
  uni.enablePullDownRefresh({})
  // #endif
})
</script>

<style lang="scss" scoped>
.home-page { padding: 24rpx; }

.search-bar {
  display: flex;
  align-items: center;
  padding: 16rpx 24rpx;
  gap: 12rpx;
  margin-bottom: 24rpx;
  .icon { font-size: 28rpx; }
  .search-input {
    flex: 1;
    height: 64rpx;
    font-size: 28rpx;
  }
  .search-btn {
    font-size: 28rpx;
    color: #ff4d4f;
    padding: 0 8rpx;
  }
}

.ai-banner {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16rpx;
  padding: 32rpx;
  margin-bottom: 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #fff;
  .ai-left {
    display: flex;
    align-items: center;
    gap: 20rpx;
  }
  .ai-emoji { font-size: 64rpx; }
  .ai-title { display: block; font-size: 32rpx; font-weight: 600; }
  .ai-sub { display: block; font-size: 24rpx; opacity: 0.9; margin-top: 4rpx; }
  .ai-arrow { font-size: 48rpx; opacity: 0.8; }
}

.section { margin-bottom: 40rpx; }
.section-header { margin-bottom: 20rpx; padding: 0 4rpx; }
.section-title { font-size: 32rpx; font-weight: 600; }
.section-more { font-size: 26rpx; color: #999; }

.categories {
  display: flex;
  flex-wrap: wrap;
  padding: 32rpx 16rpx;
}
.cat-item {
  width: 25%;
  text-align: center;
  padding: 20rpx 0;
}
.cat-icon {
  width: 96rpx; height: 96rpx;
  line-height: 96rpx;
  border-radius: 50%;
  background: #fff5f5;
  font-size: 44rpx;
  margin: 0 auto 12rpx;
  text-align: center;
}
.cat-name { font-size: 24rpx; color: #666; }

.product-list {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}
.product-card {
  width: calc(50% - 8rpx);
  padding: 0;
  overflow: hidden;
  .product-cover {
    width: 100%;
    height: 280rpx;
    background: #f5f5f5;
  }
  .product-info {
    padding: 16rpx 20rpx 20rpx;
  }
  .product-name {
    display: block;
    font-size: 28rpx;
    font-weight: 500;
    margin-bottom: 8rpx;
  }
  .product-desc {
    display: block;
    font-size: 22rpx;
    margin-bottom: 12rpx;
  }
  .product-footer { margin-top: 4rpx; }
  .price { color: #ff4d4f; }
  .price-symbol { font-size: 22rpx; }
  .price-value { font-size: 32rpx; font-weight: 600; }
  .sales { font-size: 22rpx; }
}

.loading, .empty {
  text-align: center;
  padding: 60rpx;
  color: #999;
  font-size: 26rpx;
}
</style>
