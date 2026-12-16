<template>
  <view class="search-page">
    <view class="search-bar">
      <input
        v-model="keyword"
        class="search-input"
        placeholder="搜索商品名称、品牌..."
        focus
        @confirm="doSearch"
      />
      <text v-if="keyword" class="clear-btn" @click="keyword = ''">✕</text>
      <text class="search-btn" @click="doSearch">搜索</text>
    </view>

    <!-- 热门搜索 -->
    <view v-if="!hasSearched" class="hot-section">
      <view class="section-title">热门搜索</view>
      <view class="chip-list">
        <view
          v-for="k in hotKeywords"
          :key="k"
          class="chip"
          @click="keyword = k; doSearch()"
        >{{ k }}</view>
      </view>
    </view>

    <!-- 搜索结果 -->
    <view v-else class="results">
      <view v-if="loading" class="loading">搜索中...</view>
      <view v-else-if="resultsList.length === 0" class="empty">未找到相关商品</view>
      <view v-else class="grid">
        <view
          v-for="p in resultsList"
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
            </view>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { productApi } from '@/api'
import type { Product } from '@/api/types'
import { resolveAssetUrl } from '@/config'

const keyword = ref('')
const hasSearched = ref(false)
const resultsList = ref<Product[]>([])
const loading = ref(false)

const hotKeywords = ['手机', '耳机', '笔记本', '手表', '机器人', '护肤', '咖啡']

async function doSearch() {
  if (!keyword.value.trim()) {
    hasSearched.value = false
    resultsList.value = []
    return
  }
  hasSearched.value = true
  loading.value = true
  try {
    const res = await productApi.search({ keyword: keyword.value.trim(), page: 1, size: 50 })
    resultsList.value = (res as any)?.list || []
  } catch {
    resultsList.value = []
  }
  loading.value = false
}

function goDetail(id: string) {
  uni.navigateTo({ url: `/pages/product-detail/index?id=${id}` })
}
</script>

<style lang="scss" scoped>
.search-page { padding-bottom: 60rpx; }

.search-bar {
  display: flex;
  align-items: center;
  background: #fff;
  padding: 16rpx 24rpx;
  gap: 12rpx;
  border-bottom: 1rpx solid #f0f0f0;
  position: sticky;
  top: 0;
  z-index: 10;
}
.search-input {
  flex: 1;
  height: 64rpx;
  font-size: 28rpx;
}
.clear-btn { font-size: 28rpx; color: #999; padding: 0 8rpx; }
.search-btn { font-size: 28rpx; color: #ff4d4f; }

.hot-section { padding: 32rpx 24rpx; }
.section-title { font-size: 28rpx; font-weight: 600; margin-bottom: 20rpx; }
.chip-list { display: flex; flex-wrap: wrap; gap: 16rpx; }
.chip {
  background: #fff;
  border: 1rpx solid #eee;
  border-radius: 32rpx;
  padding: 12rpx 28rpx;
  font-size: 26rpx;
  color: #666;
}

.results { padding: 24rpx; }
.loading, .empty { text-align: center; padding: 80rpx; color: #999; font-size: 28rpx; }

.grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}
.product-card {
  width: calc(50% - 8rpx);
  padding: 0;
  overflow: hidden;
  .cover { width: 100%; height: 280rpx; background: #f5f5f5; }
  .info { padding: 16rpx 20rpx 20rpx; }
  .name { display: block; font-size: 28rpx; font-weight: 500; margin-bottom: 8rpx; }
  .price { color: #ff4d4f; }
  .price-symbol { font-size: 22rpx; }
  .price-value { font-size: 32rpx; font-weight: 600; }
}
</style>
