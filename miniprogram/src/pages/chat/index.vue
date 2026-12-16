<template>
  <view class="chat-page">
    <!-- 快捷提问 -->
    <view class="quick-row" v-if="messages.length === 0">
      <view class="quick-title text-muted">试试这些问题：</view>
      <view class="quick-chips">
        <view
          v-for="q in quickQuestions"
          :key="q"
          class="chip"
          @click="sendMessage(q)"
        >{{ q }}</view>
      </view>
    </view>

    <!-- 消息列表 -->
    <scroll-view
      class="msg-list"
      scroll-y
      :scroll-into-view="scrollTarget"
      scroll-with-animation
    >
      <view v-if="messages.length === 0" class="welcome">
        <view class="welcome-icon">🤖</view>
        <text class="welcome-title">你好，我是你的 AI 导购助手</text>
        <text class="welcome-desc">告诉我你的需求，我帮你挑选最合适的商品</text>
      </view>

      <view v-for="(msg, i) in messages" :key="i" :id="'msg-' + i" class="msg-item">
        <view v-if="msg.role === 'user'" class="msg-user">
          <view class="bubble user">{{ msg.content }}</view>
        </view>
        <view v-else class="msg-bot">
          <view class="bot-avatar">🤖</view>
          <view class="bubble bot">
            <text class="reply-text">{{ msg.content }}</text>
            <!-- 推荐商品 -->
            <view v-if="msg.products?.length" class="rec-list">
              <view
                v-for="p in msg.products"
                :key="p.id"
                class="rec-item"
                @click="goDetail(p.id)"
              >
                <image class="rec-cover" :src="resolveAssetUrl(p.coverImage)" mode="aspectFill" />
                <view class="rec-info">
                  <text class="rec-name ellipsis">{{ p.name }}</text>
                  <text class="rec-price">¥{{ p.price }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>
      </view>

      <view v-if="loading" class="msg-bot">
        <view class="bot-avatar">🤖</view>
        <view class="bubble bot">
          <text class="typing">AI 正在思考中<span>...</span></text>
        </view>
      </view>
    </scroll-view>

    <!-- 输入栏 -->
    <view class="input-bar">
      <input
        v-model="input"
        class="chat-input"
        placeholder="告诉我你想买什么..."
        :disabled="loading"
        @confirm="onSend"
      />
      <button class="send-btn" :disabled="loading || !input.trim()" @click="onSend">发送</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { agentApi } from '@/api'
import type { Product } from '@/api/types'
import { resolveAssetUrl } from '@/config'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

interface Message {
  role: 'user' | 'bot'
  content: string
  products?: Product[]
}

const messages = ref<Message[]>([])
const input = ref('')
const loading = ref(false)
const conversationId = ref<string | undefined>(undefined)
const scrollTarget = ref('')

const quickQuestions = [
  '我想买一款性价比高的手机',
  '推荐适合送女朋友的礼物',
  '笔记本电脑怎么选？',
  '帮我对比两款耳机'
]

async function sendMessage(text: string) {
  if (!text.trim() || loading.value) return

  // 登录检查
  if (!auth.isLoggedIn) {
    uni.showModal({
      title: '需要登录',
      content: 'AI 导购需要登录后使用',
      success: (res) => {
        if (res.confirm) uni.navigateTo({ url: '/pages/login/index' })
      }
    })
    return
  }

  messages.value.push({ role: 'user', content: text })
  input.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const res = await agentApi.chat({
      message: text,
      conversationId: conversationId.value
    })
    conversationId.value = res.conversationId
    messages.value.push({
      role: 'bot',
      content: res.reply,
      products: res.recommendedProducts
    })
  } catch (e: any) {
    messages.value.push({ role: 'bot', content: '抱歉，AI 暂时无法回答，请稍后再试' })
  }
  loading.value = false
  scrollToBottom()
}

function onSend() {
  sendMessage(input.value)
}

function scrollToBottom() {
  nextTick(() => {
    const idx = messages.value.length - 1
    if (idx >= 0) scrollTarget.value = 'msg-' + idx
  })
}

function goDetail(id: string) {
  uni.navigateTo({ url: `/pages/product-detail/index?id=${id}` })
}
</script>

<style lang="scss" scoped>
.chat-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f9f9f9;
}

.quick-row { padding: 24rpx; }
.quick-title { font-size: 26rpx; margin-bottom: 16rpx; }
.quick-chips { display: flex; flex-wrap: wrap; gap: 16rpx; }
.chip {
  background: #fff;
  border: 1rpx solid #eee;
  border-radius: 32rpx;
  padding: 12rpx 24rpx;
  font-size: 26rpx;
  color: #666;
}

.msg-list {
  flex: 1;
  padding: 24rpx;
}

.welcome {
  text-align: center;
  padding: 80rpx 40rpx;
}
.welcome-icon { font-size: 120rpx; margin-bottom: 24rpx; }
.welcome-title { display: block; font-size: 32rpx; font-weight: 600; margin-bottom: 12rpx; }
.welcome-desc { display: block; font-size: 26rpx; color: #999; }

.msg-item { margin-bottom: 32rpx; }
.msg-user { display: flex; justify-content: flex-end; }
.msg-bot { display: flex; gap: 16rpx; }

.bubble {
  max-width: 75%;
  padding: 20rpx 24rpx;
  border-radius: 16rpx;
  font-size: 28rpx;
  line-height: 1.6;
  word-break: break-all;
}
.bubble.user {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
  border-top-right-radius: 4rpx;
}
.bubble.bot {
  background: #fff;
  color: #333;
  border-top-left-radius: 4rpx;
  box-shadow: 0 2rpx 12rpx rgba(0,0,0,0.04);
}

.bot-avatar {
  width: 64rpx; height: 64rpx;
  background: #fff;
  border-radius: 50%;
  text-align: center;
  line-height: 64rpx;
  font-size: 32rpx;
  flex-shrink: 0;
}

.typing {
  color: #999;
  font-size: 28rpx;
}

.rec-list { margin-top: 16rpx; border-top: 1rpx solid #f5f5f5; padding-top: 16rpx; }
.rec-item {
  display: flex;
  gap: 12rpx;
  padding: 12rpx 0;
}
.rec-cover { width: 80rpx; height: 80rpx; border-radius: 8rpx; background: #f5f5f5; }
.rec-info { flex: 1; min-width: 0; }
.rec-name { display: block; font-size: 24rpx; margin-bottom: 8rpx; }
.rec-price { font-size: 26rpx; color: #ff4d4f; font-weight: 600; }

.input-bar {
  display: flex;
  align-items: center;
  padding: 16rpx 24rpx;
  background: #fff;
  border-top: 1rpx solid #eee;
  gap: 16rpx;
}
.chat-input {
  flex: 1;
  height: 80rpx;
  background: #f5f5f5;
  border-radius: 40rpx;
  padding: 0 32rpx;
  font-size: 28rpx;
}
.send-btn {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
  border: none;
  border-radius: 40rpx;
  font-size: 28rpx;
  line-height: 72rpx;
  padding: 0 36rpx;
  margin: 0;
}
</style>
