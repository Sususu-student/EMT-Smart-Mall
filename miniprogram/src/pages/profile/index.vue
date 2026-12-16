<template>
  <view class="profile-page">
    <!-- 用户信息卡片 -->
    <view class="user-card">
      <view v-if="auth.isLoggedIn" class="logged">
        <view class="avatar">{{ auth.user?.nickname?.[0] || auth.user?.username?.[0] || 'U' }}</view>
        <view class="user-info">
          <text class="nickname">{{ auth.user?.nickname || auth.user?.username }}</text>
          <text class="email text-muted">{{ auth.user?.email || '未绑定邮箱' }}</text>
        </view>
      </view>
      <view v-else class="not-logged" @click="goLogin">
        <view class="avatar">?</view>
        <view>
          <text class="nickname">点击登录</text>
          <text class="email text-muted">登录后享更多服务</text>
        </view>
      </view>
    </view>

    <!-- 订单快捷入口 -->
    <view class="card orders-quick">
      <view class="quick-header flex-between" @click="goOrders">
        <text class="title">我的订单</text>
        <text class="more text-muted">全部订单 ›</text>
      </view>
      <view class="quick-grid">
        <view class="quick-item" @click="goOrders('UNPAID')">
          <view class="qi-icon">💳</view>
          <text class="qi-label">待付款</text>
        </view>
        <view class="quick-item" @click="goOrders('PAID')">
          <view class="qi-icon">📦</view>
          <text class="qi-label">待发货</text>
        </view>
        <view class="quick-item" @click="goOrders('SHIPPED')">
          <view class="qi-icon">🚚</view>
          <text class="qi-label">待收货</text>
        </view>
        <view class="quick-item" @click="goOrders('COMPLETED')">
          <view class="qi-icon">✅</view>
          <text class="qi-label">已完成</text>
        </view>
      </view>
    </view>

    <!-- 功能菜单 -->
    <view class="card menu-list">
      <view class="menu-item" @click="goFavorites">
        <text class="mi-icon">❤️</text>
        <text class="mi-label flex-1">我的收藏</text>
        <text class="mi-arrow">›</text>
      </view>
      <view class="menu-item" @click="goHistory">
        <text class="mi-icon">👁️</text>
        <text class="mi-label flex-1">浏览记录</text>
        <text class="mi-arrow">›</text>
      </view>
      <view class="menu-item" @click="goAddress">
        <text class="mi-icon">📍</text>
        <text class="mi-label flex-1">收货地址</text>
        <text class="mi-arrow">›</text>
      </view>
      <view class="menu-item" @click="goAfterSale">
        <text class="mi-icon">🔧</text>
        <text class="mi-label flex-1">售后服务</text>
        <text class="mi-arrow">›</text>
      </view>
      <view class="menu-item" @click="goCustomerService">
        <text class="mi-icon">💬</text>
        <text class="mi-label flex-1">联系客服</text>
        <text class="mi-arrow">›</text>
      </view>
    </view>

    <!-- 设置 -->
    <view class="card menu-list">
      <view class="menu-item" @click="goAbout">
        <text class="mi-icon">ℹ️</text>
        <text class="mi-label flex-1">关于我们</text>
        <text class="mi-arrow">›</text>
      </view>
      <view v-if="auth.isLoggedIn" class="menu-item logout" @click="handleLogout">
        <text class="mi-label" style="color: #ff4d4f;">退出登录</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

function goLogin() { uni.navigateTo({ url: '/pages/login/index' }) }
function goOrders(status?: string) {
  // 小程序页面无法传参给 tabBar，直接跳转
  uni.navigateTo({ url: '/pages/orders/index' })
}
function goFavorites() { uni.showToast({ title: '功能开发中', icon: 'none' }) }
function goHistory() { uni.showToast({ title: '功能开发中', icon: 'none' }) }
function goAddress() { uni.showToast({ title: '功能开发中', icon: 'none' }) }
function goAfterSale() { uni.showToast({ title: '功能开发中', icon: 'none' }) }
function goCustomerService() { uni.showToast({ title: '功能开发中', icon: 'none' }) }
function goAbout() {
  uni.showModal({
    title: '智选商城',
    content: 'AI 智能导购电商\nVersion 1.0.0\n\n基于 Vue3 + Spring Boot + uni-app 构建',
    showCancel: false
  })
}

function handleLogout() {
  uni.showModal({
    title: '提示',
    content: '确定退出登录吗？',
    success: (res) => {
      if (res.confirm) {
        auth.logout()
        uni.showToast({ title: '已退出', icon: 'none' })
      }
    }
  })
}
</script>

<style lang="scss" scoped>
.profile-page { padding-bottom: 60rpx; }

.user-card {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
  padding: 60rpx 40rpx;
}
.logged, .not-logged {
  display: flex;
  align-items: center;
  gap: 24rpx;
}
.avatar {
  width: 120rpx; height: 120rpx;
  background: rgba(255,255,255,0.25);
  border-radius: 50%;
  text-align: center;
  line-height: 120rpx;
  font-size: 56rpx;
  font-weight: 600;
  flex-shrink: 0;
}
.nickname { display: block; font-size: 36rpx; font-weight: 600; }
.email { display: block; font-size: 24rpx; margin-top: 8rpx; opacity: 0.9; color: #fff !important; }

.card { margin: 24rpx; padding: 28rpx; }

.quick-header { margin-bottom: 24rpx; }
.title { font-size: 30rpx; font-weight: 600; }
.more { font-size: 24rpx; }

.quick-grid {
  display: flex;
  justify-content: space-around;
}
.quick-item {
  text-align: center;
  padding: 16rpx;
}
.qi-icon { font-size: 48rpx; margin-bottom: 8rpx; }
.qi-label { font-size: 24rpx; color: #666; }

.menu-list { padding: 0 28rpx; }
.menu-item {
  display: flex;
  align-items: center;
  padding: 28rpx 0;
  border-bottom: 1rpx solid #f5f5f5;
}
.menu-item:last-child { border-bottom: none; }
.mi-icon { font-size: 36rpx; margin-right: 20rpx; }
.mi-label { font-size: 28rpx; }
.mi-arrow { font-size: 32rpx; color: #ccc; }
.logout { justify-content: center; padding: 32rpx 0; }
</style>
