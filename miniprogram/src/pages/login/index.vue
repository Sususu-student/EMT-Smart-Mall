<template>
  <view class="login-page">
    <view class="header">
      <view class="logo">🛒</view>
      <text class="app-name">智选商城</text>
      <text class="app-slogan">AI 智能导购 · 帮你选好物</text>
    </view>

    <view class="form card">
      <view class="title">{{ isRegister ? '注册账号' : '登录账号' }}</view>

      <view class="field">
        <text class="label">用户名</text>
        <input v-model="username" class="input" placeholder="请输入用户名" />
      </view>

      <view class="field">
        <text class="label">密码</text>
        <input v-model="password" class="input" type="password" placeholder="请输入密码" />
      </view>

      <view v-if="isRegister" class="field">
        <text class="label">昵称（可选）</text>
        <input v-model="nickname" class="input" placeholder="给自己起个昵称" />
      </view>

      <button class="btn-primary submit-btn" :disabled="loading" @click="handleSubmit">
        {{ loading ? '处理中...' : (isRegister ? '注册' : '登录') }}
      </button>

      <view class="switch-row">
        <text class="link" @click="toggleMode">
          {{ isRegister ? '已有账号？去登录' : '没有账号？去注册' }}
        </text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const isRegister = ref(false)
const username = ref('')
const password = ref('')
const nickname = ref('')
const loading = ref(false)

function toggleMode() {
  isRegister.value = !isRegister.value
}

async function handleSubmit() {
  if (!username.value.trim() || !password.value.trim()) {
    uni.showToast({ title: '请填写用户名和密码', icon: 'none' })
    return
  }
  loading.value = true
  try {
    if (isRegister.value) {
      await auth.register({
        username: username.value.trim(),
        password: password.value,
        nickname: nickname.value.trim() || undefined
      })
      uni.showToast({ title: '注册成功', icon: 'success' })
    } else {
      await auth.login(username.value.trim(), password.value)
      uni.showToast({ title: '登录成功', icon: 'success' })
    }
    setTimeout(() => {
      uni.switchTab({ url: '/pages/home/index' })
    }, 600)
  } catch {
    // request 层已经弹 toast，这里不重复
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #fff5f5 0%, #f5f5f5 100%);
  padding: 100rpx 48rpx 48rpx;
}

.header {
  text-align: center;
  margin-bottom: 60rpx;
  .logo { font-size: 100rpx; margin-bottom: 16rpx; }
  .app-name {
    display: block;
    font-size: 48rpx;
    font-weight: 700;
    color: #333;
  }
  .app-slogan {
    display: block;
    font-size: 26rpx;
    color: #999;
    margin-top: 8rpx;
  }
}

.form {
  padding: 48rpx 32rpx;
}

.title {
  font-size: 36rpx;
  font-weight: 600;
  margin-bottom: 40rpx;
  text-align: center;
}

.field {
  margin-bottom: 32rpx;
  .label {
    display: block;
    font-size: 26rpx;
    color: #666;
    margin-bottom: 12rpx;
  }
  .input {
    width: 100%;
    height: 88rpx;
    background: #f8f8f8;
    border-radius: 12rpx;
    padding: 0 24rpx;
    font-size: 30rpx;
  }
}

.submit-btn {
  margin-top: 48rpx;
  border: none;
  width: 100%;
  line-height: 88rpx;
}

.switch-row {
  text-align: center;
  margin-top: 24rpx;
  .link {
    font-size: 26rpx;
    color: #ff4d4f;
  }
}
</style>
