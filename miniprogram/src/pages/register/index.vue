<template>
  <view class="register-page">
    <view class="header">
      <text class="title">注册账号</text>
      <text class="subtitle">加入智选商城，开启 AI 导购购物体验</text>
    </view>

    <view class="form card">
      <view class="field">
        <text class="label">用户名</text>
        <input v-model="username" class="input" placeholder="3-20 位字符" />
      </view>

      <view class="field">
        <text class="label">昵称（可选）</text>
        <input v-model="nickname" class="input" placeholder="给自己起个昵称" />
      </view>

      <view class="field">
        <text class="label">密码</text>
        <input v-model="password" class="input" type="password" placeholder="至少 6 位" />
      </view>

      <view class="field">
        <text class="label">确认密码</text>
        <input v-model="confirmPassword" class="input" type="password" placeholder="再次输入密码" />
      </view>

      <button class="btn-primary submit-btn" :disabled="loading" @click="handleSubmit">
        {{ loading ? '注册中...' : '立即注册' }}
      </button>

      <view class="switch-row">
        <text class="text-muted">已有账号？</text>
        <text class="link" @click="goLogin">去登录</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const username = ref('')
const nickname = ref('')
const password = ref('')
const confirmPassword = ref('')
const loading = ref(false)

async function handleSubmit() {
  if (!username.value.trim() || !password.value) {
    uni.showToast({ title: '请填写用户名和密码', icon: 'none' })
    return
  }
  if (password.value.length < 6) {
    uni.showToast({ title: '密码至少 6 位', icon: 'none' })
    return
  }
  if (password.value !== confirmPassword.value) {
    uni.showToast({ title: '两次密码不一致', icon: 'none' })
    return
  }
  loading.value = true
  try {
    await auth.register({
      username: username.value.trim(),
      password: password.value,
      nickname: nickname.value.trim() || undefined
    })
    uni.showToast({ title: '注册成功', icon: 'success' })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/home/index' })
    }, 600)
  } catch {
    // request 层已处理
  } finally {
    loading.value = false
  }
}

function goLogin() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.register-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #fff5f5 0%, #f5f5f5 100%);
  padding: 80rpx 48rpx 48rpx;
}

.header { text-align: center; margin-bottom: 48rpx; }
.title { display: block; font-size: 44rpx; font-weight: 700; margin-bottom: 12rpx; }
.subtitle { display: block; font-size: 26rpx; color: #999; }

.form { padding: 48rpx 32rpx; }

.field { margin-bottom: 28rpx; }
.label { display: block; font-size: 26rpx; color: #666; margin-bottom: 12rpx; }
.input {
  width: 100%;
  height: 88rpx;
  background: #f8f8f8;
  border-radius: 12rpx;
  padding: 0 24rpx;
  font-size: 30rpx;
}

.submit-btn { margin-top: 40rpx; border: none; width: 100%; line-height: 88rpx; }

.switch-row { text-align: center; margin-top: 32rpx; }
.link { font-size: 26rpx; color: #ff4d4f; margin-left: 8rpx; }
</style>
