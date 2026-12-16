import { API_BASE, TOKEN_KEY, USER_KEY } from '@/config'
import { storage } from './storage'

interface RequestOptions {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH'
  data?: Record<string, unknown> | string
  params?: Record<string, unknown>
  header?: Record<string, string>
  timeout?: number
  /** 静默模式：不弹错误 toast，调用方自己处理 */
  silent?: boolean
}

interface ApiResponse<T = unknown> {
  code: number
  message?: string
  data?: T
}

const DEFAULT_TIMEOUT = 60000

/** 续期中的共享 Promise：并发请求同时 401 时只刷新一次 */
let refreshing: Promise<string> | null = null

/**
 * 统一请求封装，替代 axios。
 * - 自动加 Bearer token
 * - 自动解包 ApiResponse（code===0 返回 data，否则抛错）
 * - 401 自动尝试 refresh，失败则清除登录态跳登录
 */
export function request<T = unknown>(options: RequestOptions): Promise<T> {
  return new Promise((resolve, reject) => {
    const token = storage.get<string>(TOKEN_KEY)
    const header: Record<string, string> = {
      'Content-Type': 'application/json',
      ...options.header
    }
    if (token) {
      header['Authorization'] = `Bearer ${token}`
    }

    // params 拼到 URL 上
    let url = options.url
    if (options.params && Object.keys(options.params).length > 0) {
      const qs = Object.entries(options.params)
        .filter(([, v]) => v !== undefined && v !== null && v !== '')
        .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`)
        .join('&')
      url += (url.includes('?') ? '&' : '?') + qs
    }

    const fullUrl = url.startsWith('http') ? url : API_BASE + url

    uni.request({
      url: fullUrl,
      method: (options.method || 'GET') as any,
      data: options.data as any,
      header,
      timeout: options.timeout ?? DEFAULT_TIMEOUT,
      success: async (res) => {
        const status = res.statusCode
        const body = res.data as ApiResponse<T> | string

        // HTTP 200 但业务层报错
        if (status === 200 && typeof body === 'object' && body !== null) {
          if (body.code === 0) {
            resolve(body.data as T)
            return
          }

          // 业务错误统一处理
          const msg = body.message || '请求失败'

          // 401：尝试静默续期
          if (status === 401 && token && !options.silent) {
            try {
              const fresh = await refreshToken(token)
              storage.set(TOKEN_KEY, fresh)
              // 重放原请求
              const retryHeader = { ...header, Authorization: `Bearer ${fresh}` }
              uni.request({
                url: fullUrl,
                method: (options.method || 'GET') as any,
                data: options.data as any,
                header: retryHeader,
                timeout: options.timeout ?? DEFAULT_TIMEOUT,
                success: (retryRes) => {
                  const retryBody = retryRes.data as ApiResponse<T>
                  if (retryRes.statusCode === 200 && retryBody?.code === 0) {
                    resolve(retryBody.data as T)
                  } else {
                    handleAuthExpired(options.silent)
                    reject(new Error(retryBody?.message || '登录已过期'))
                  }
                },
                fail: () => reject(new Error('网络错误'))
              })
              return
            } catch {
              handleAuthExpired(options.silent)
              reject(new Error(msg))
              return
            }
          }

          if (!options.silent) {
            uni.showToast({ title: msg, icon: 'none' })
          }
          reject(new Error(msg))
          return
        }

        // HTTP 非 200
        const errMsg = (typeof body === 'object' ? body?.message : '') ||
          (status === 401 ? '请先登录' : status === 404 ? '资源不存在' : `请求失败(${status})`)
        if (!options.silent) {
          uni.showToast({ title: errMsg, icon: 'none' })
        }
        reject(new Error(errMsg))
      },
      fail: (err) => {
        const msg = err.errMsg?.includes('timeout') ? '请求超时，请稍后重试' : '网络连接失败，请检查后端服务'
        if (!options.silent) {
          uni.showToast({ title: msg, icon: 'none' })
        }
        reject(new Error(msg))
      }
    })
  })
}

async function refreshToken(token: string): Promise<string> {
  if (!refreshing) {
    refreshing = request<{ token?: string }>({
      url: '/user/refresh',
      method: 'POST',
      data: { token },
      silent: true
    })
      .then((data) => {
        if (!data?.token) throw new Error('续期失败')
        return data.token
      })
      .finally(() => {
        refreshing = null
      })
  }
  return refreshing
}

function handleAuthExpired(silent?: boolean) {
  storage.remove(TOKEN_KEY)
  storage.remove(USER_KEY)
  if (!silent) {
    uni.showToast({ title: '登录已过期，请重新登录', icon: 'none' })
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/login/index' })
    }, 800)
  }
}

/** 快捷方法 */
export const http = {
  get: <T = unknown>(url: string, params?: Record<string, unknown>, silent?: boolean) =>
    request<T>({ url, method: 'GET', params, silent }),
  post: <T = unknown>(url: string, data?: Record<string, unknown>, silent?: boolean) =>
    request<T>({ url, method: 'POST', data, silent }),
  put: <T = unknown>(url: string, data?: Record<string, unknown>, silent?: boolean) =>
    request<T>({ url, method: 'PUT', data, silent }),
  del: <T = unknown>(url: string, silent?: boolean) =>
    request<T>({ url, method: 'DELETE', silent })
}
