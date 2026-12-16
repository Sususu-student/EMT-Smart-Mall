<script setup lang="ts">
/**
 * 品牌标：棱镜三角（Prism）。
 * 光从左进来 → 穿过三角 → 右边折出一道橙色光。
 * 三面棱镜"挑中一件"是品牌隐喻，动画就是这个过程的可视化：
 *   描边自身 → 白到橙的渐变必须在 path 上画，用 CSS 变量在 SVG 里传递做不到，
 *   所以这里把渐变和滤镜的 id 按实例序号区分，避免同页多实例互相覆盖。
 */
import { computed, useId } from 'vue'

const props = withDefaults(
  defineProps<{
    size?: number
    /** 动画：true 常驻播放；false 静态；'hover' 只在鼠标移上去时播放 */
    animated?: boolean | 'hover'
  }>(),
  { size: 40, animated: true }
)

/** SVG 内部 id 需要全局唯一，同一个页面可能同时出现多个 logo */
const uid = useId().replace(/[^a-zA-Z0-9]/g, '')
const gid = `pzG${uid}`
const fid = `pzF${uid}`

const classes = computed(() => [
  'prism-logo',
  props.animated === true ? 'is-animated' : props.animated === 'hover' ? 'is-hover' : ''
])
</script>

<template>
  <svg
    :class="classes"
    :width="size"
    :height="size"
    viewBox="0 0 120 120"
    role="img"
    aria-label="智选 PRISMALL"
  >
    <defs>
      <linearGradient :id="gid" x1="0" x2="1">
        <stop offset="0" stop-color="#ffcf8a" />
        <stop offset="1" stop-color="#ff5a1f" />
      </linearGradient>
      <filter :id="fid" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur stdDeviation="3" result="b" />
        <feMerge>
          <feMergeNode in="b" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>
    </defs>

    <rect width="120" height="120" rx="30" class="plate" />

    <g stroke-linecap="round" fill="none">
      <path class="in" pathLength="1" d="M8 42L45 58" />
      <path class="in in-2" pathLength="1" d="M8 58H45" />
      <path class="in in-3" pathLength="1" d="M8 74L45 58" />
    </g>

    <path class="face" d="M60 30L88 82H32Z" />
    <path class="tri" pathLength="1" d="M60 30L88 82H32Z" />
    <path class="mid" pathLength="1" d="M45 58H75" />
    <path
      class="out"
      pathLength="1"
      d="M75 58L112 66"
      :stroke="`url(#${gid})`"
      :filter="`url(#${fid})`"
    />
    <circle class="spark" cx="112" cy="66" r="4" :filter="`url(#${fid})`" />
  </svg>
</template>

<style scoped>
.prism-logo {
  flex-shrink: 0;
  display: block;
}

/* ---------- 静态形态 ---------- */
.plate {
  fill: var(--logo-plate, #15110e);
}

.in {
  stroke: #ffffff66;
  stroke-width: 2.5;
}

.face {
  /* 三角内部那层暖色面，静态时就是 .28 左右的橙色；动画里从 0 淡入 */
  fill: rgba(255, 138, 76, 0.28);
}

.tri {
  fill: none;
  stroke: #fff;
  stroke-width: 4;
  stroke-linejoin: round;
}

.mid {
  fill: none;
  stroke: #ffcf8a;
  stroke-width: 2.2;
}

.out {
  fill: none;
  stroke-width: 6;
  stroke-linecap: round;
}

.spark {
  fill: #fff;
  opacity: 0;
}

/* ---------- 动画 ---------- */
.is-animated .tri,
.is-hover:hover .tri {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: pzTri 2.8s ease-in-out infinite;
}

.is-animated .face,
.is-hover:hover .face {
  animation: pzCore 2.8s ease-in-out infinite;
}

.is-animated .mid,
.is-hover:hover .mid {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: pzMid 2.8s ease-in-out infinite;
}

.is-animated .out,
.is-hover:hover .out {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: pzOut 2.8s cubic-bezier(0.2, 0.8, 0.2, 1) infinite;
}

.is-animated .in,
.is-hover:hover .in {
  stroke-dasharray: 0.28 0.72;
  animation: pzIn 1.4s linear infinite;
}

.is-animated .in-2,
.is-hover:hover .in-2 {
  animation-delay: -0.45s;
}

.is-animated .in-3,
.is-hover:hover .in-3 {
  animation-delay: -0.9s;
}

.is-animated .spark,
.is-hover:hover .spark {
  transform-origin: 112px 66px;
  animation: pzSpark 2.8s ease-out infinite;
}

@keyframes pzTri {
  0% {
    stroke-dashoffset: 1;
  }
  30%,
  82% {
    stroke-dashoffset: 0;
  }
  100% {
    stroke-dashoffset: -1;
  }
}

@keyframes pzIn {
  from {
    stroke-dashoffset: 1;
  }
  to {
    stroke-dashoffset: 0;
  }
}

@keyframes pzCore {
  0%,
  28% {
    opacity: 0;
  }
  45% {
    opacity: 1;
  }
  82% {
    opacity: 0.7;
  }
  100% {
    opacity: 0;
  }
}

@keyframes pzMid {
  0%,
  30% {
    stroke-dashoffset: 1;
  }
  45%,
  82% {
    stroke-dashoffset: 0;
  }
  100% {
    stroke-dashoffset: -1;
  }
}

@keyframes pzOut {
  0%,
  42% {
    stroke-dashoffset: 1;
  }
  62%,
  84% {
    stroke-dashoffset: 0;
  }
  100% {
    stroke-dashoffset: -1;
  }
}

@keyframes pzSpark {
  0%,
  58% {
    opacity: 0;
    transform: scale(0.2);
  }
  66% {
    opacity: 1;
    transform: scale(1.5);
  }
  84% {
    opacity: 0.9;
    transform: scale(1);
  }
  100% {
    opacity: 0;
    transform: scale(0.4);
  }
}

/* 尊重系统的"减少动态效果" */
@media (prefers-reduced-motion: reduce) {
  .is-animated .tri,
  .is-animated .face,
  .is-animated .mid,
  .is-animated .out,
  .is-animated .in,
  .is-animated .spark {
    animation: none;
  }
  .is-animated .tri,
  .is-animated .mid,
  .is-animated .out {
    stroke-dashoffset: 0;
  }
  .is-animated .face {
    opacity: 1;
  }
}
</style>