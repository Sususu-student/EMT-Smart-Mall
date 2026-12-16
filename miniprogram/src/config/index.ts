/**
 * 全局配置
 * 小程序开发阶段用本地后端，上线后改成 HTTPS 域名
 */

// #ifdef MP-WEIXIN
// 微信小程序：本地开发走 localhost（需在微信开发者工具勾选「不校验合法域名」）
// 线上部署改成你的 HTTPS 域名，如 https://api.yourdomain.com/api
export const API_BASE = 'http://localhost:8080/api'
export const API_ORIGIN = 'http://localhost:8080'
// #endif

// #ifdef H5
export const API_BASE = '/api'
export const API_ORIGIN = ''
// #endif

export const APP_NAME = '智选商城'
export const TOKEN_KEY = 'sg_token'
export const USER_KEY = 'sg_user'

/** 把后端返回的相对路径转成可访问的绝对地址 */
export function resolveAssetUrl(url?: string | null): string {
  if (!url) return ''
  if (/^(https?:)?\/\//.test(url) || url.startsWith('data:') || url.startsWith('blob:')) {
    return url
  }
  return `${API_ORIGIN}${url.startsWith('/') ? '' : '/'}${url}`
}
