/**
 * 存储工具：抽象 uni.getStorageSync/setStorageSync 的调用
 * 方便将来做替换或类型检查
 */
export const storage = {
  get<T = unknown>(key: string): T | null {
    try {
      const raw = uni.getStorageSync(key)
      if (!raw) return null
      // 如果是 JSON 字符串就尝试解析
      if (typeof raw === 'string') {
        try {
          return JSON.parse(raw) as T
        } catch {
          return raw as unknown as T
        }
      }
      return raw as unknown as T
    } catch {
      return null
    }
  },
  set(key: string, value: unknown): void {
    try {
      const data = typeof value === 'object' ? JSON.stringify(value) : value
      uni.setStorageSync(key, data)
    } catch {
      // ignore
    }
  },
  remove(key: string): void {
    try {
      uni.removeStorageSync(key)
    } catch {
      // ignore
    }
  }
}
