<template>
  <view class="products-page">
    <!-- 搜索栏 -->
    <view class="search-bar">
      <input v-model="keyword" class="search-input" placeholder="搜索商品" @confirm="onSearch" />
      <text class="search-btn" @click="onSearch">搜索</text>
    </view>

    <!-- 分类筛选 -->
    <scroll-view v-if="categories.length" class="cat-scroll" scroll-x enable-flex>
      <view
        v-for="cat in categories"
        :key="cat.id"
        class="cat-chip"
        :class="{ active: selectedCat === cat.id }"
        @click="selectCategory(cat.id)"
      >{{ cat.name }}</view>
    </scroll-view>

    <!-- 商品网格 -->
    <view class="grid">
      <view
        v-for="p in products"
        :key="p.id"
        class="product-card card"
        @click="goDetail(p.id)"
      >
        <image class="cover" :src="resolveAssetUrl(p.coverImage)" mode="aspectFill" />
        <view class="info">
          <text class="name ellipsis">{{ p.name }}</text>
          <view class="flex-between footer">
            <view class="price">
              <text class="price-symbol">¥</text>
              <text class="price-value">{{ p.price }}</text>
            </view>
            <text class="sales text-muted">{{ p.sales || 0 }}已售</text>
          </view>
        </view>
      </view>
      <view v-if="loading" class="loading">加载中...</view>
      <view v-else-if="products.length === 0" class="empty">暂无商品</view>
    </view>

    <!-- 上拉加载更多 -->
    <view v-if="hasMore" class="load-more" @click="loadMore">加载更多</view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { productApi } from '@/api'
import type { Product, Category } from '@/api/types'
import { resolveAssetUrl } from '@/config'

const keyword = ref('')
const categories = ref<Category[]>([])
const selectedCat = ref<string | null>(null)
const products = ref<Product[]>([])
const page = ref(1)
const loading = ref(false)
const hasMore = ref(true)

onLoad((options) => {
  if (options?.categoryId) {
    selectedCat.value = options.categoryId
  }
})

async function loadCategories() {
  const res = await productApi.categories().catch(() => [])
  categories.value = res as Category[]
}

async function load(reset = false) {
  if (loading.value) return
  loading.value = true
  if (reset) {
    page.value = 1
    hasMore.value = true
    products.value = []
  }
  try {
    const params: Record<string, unknown> = { page: page.value, size: 20 }
    if (keyword.value.trim()) params.keyword = keyword.value.trim()
    if (selectedCat.value) params.categoryId = selectedCat.value

    const res = await productApi.list(params)
    const list = (res as any)?.list || []
    products.value = reset ? list : [...products.value, ...list]
    hasMore.value = list.length >= 20
    page.value++
  } catch {
    // silent
  } finally {
    loading.value = false
  }
}

function loadMore() { load(false) }
function onSearch() { load(true) }
function selectCategory(id: string | null) {
  selectedCat.value = selectedCat.value === id ? null : id
  load(true)
}
function goDetail(id: string) {
  uni.navigateTo({ url: `/pages/product-detail/index?id=${id}` })
}

onMounted(async () => {
  await loadCategories()
  await load(true)
})
</script>

<style lang="scss" scoped>
.products-page { padding-bottom: 40rpx; }

.search-bar {
  display: flex;
  align-items: center;
  background: #fff;
  padding: 16rpx 24rpx;
  gap: 12rpx;
  .search-input { flex: 1; height: 64rpx; font-size: 28rpx; }
  .search-btn { font-size: 28rpx; color: #ff4d4f; padding: 0 8rpx; }
}

.cat-scroll {
  white-space: nowrap;
  background: #fff;
  padding: 16rpx 16rpx 24rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.cat-chip {
  display: inline-block;
  padding: 10rpx 24rpx;
  margin-right: 16rpx;
  background: #f5f5f5;
  border-radius: 32rpx;
  font-size: 26rpx;
  color: #666;
}
.cat-chip.active {
  background: #ff4d4f;
  color: #fff;
}

.grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
  padding: 24rpx;
}

.product-card {
  width: calc(50% - 8rpx);
  padding: 0;
  overflow: hidden;
  .cover { width: 100%; height: 280rpx; background: #f5f5f5; }
  .info { padding: 16rpx 20rpx 20rpx; }
  .name { display: block; font-size: 28rpx; font-weight: 500; margin-bottom: 12rpx; }
  .footer { margin-top: 4rpx; }
  .price { color: #ff4d4f; }
  .price-symbol { font-size: 22rpx; }
  .price-value { font-size: 32rpx; font-weight: 600; }
  .sales { font-size: 22rpx; }
}

.loading, .empty, .load-more {
  text-align: center;
  padding: 40rpx;
  color: #999;
  font-size: 26rpx;
}
.load-more { color: #ff4d4f; }
</style>
