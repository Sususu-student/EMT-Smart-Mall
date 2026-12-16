<script setup lang="ts">
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'

onLaunch(() => {
  console.log('[App] 启动')
})

onShow(() => {
  console.log('[App] 进入前台')
})

onHide(() => {
  console.log('[App] 进入后台')
})
</script>

<style lang="scss">
@import './styles/variables.scss';

page {
  background-color: #f5f5f5;
  font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
  font-size: 28rpx;
  color: #333;
  box-sizing: border-box;
}

view, text {
  box-sizing: border-box;
}

.container {
  padding: 24rpx;
}

.btn-primary {
  background: linear-gradient(135deg, #ff6b6b, #ff4d4f);
  color: #fff;
  border-radius: 48rpx;
  font-size: 30rpx;
  font-weight: 500;
  padding: 20rpx 0;
  text-align: center;
}

.btn-primary:active {
  opacity: 0.85;
}

.card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.04);
}

.price {
  color: #ff4d4f;
  font-weight: 600;
}

.price-symbol {
  font-size: 24rpx;
}

.price-value {
  font-size: 36rpx;
}

.price-small {
  font-size: 28rpx;
}

.text-muted {
  color: #999;
}

.text-primary {
  color: #ff4d4f;
}

.flex {
  display: flex;
}

.flex-center {
  display: flex;
  align-items: center;
  justify-content: center;
}

.flex-between {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.flex-1 {
  flex: 1;
}

.ellipsis {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.divider {
  height: 1rpx;
  background: #eee;
  margin: 24rpx 0;
}
</style>
