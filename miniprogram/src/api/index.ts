import { http } from '@/utils/request'
import type {
  LoginResponse,
  ProfileVO,
  User,
  Address,
  Category,
  Product,
  PageResult,
  CartSummary,
  Order,
  ChatResponse
} from './types'

/** ========== 认证 ========== */
export const authApi = {
  login: (data: { username: string; password: string }) =>
    http.post<LoginResponse>('/user/login', data),
  register: (data: { username: string; password: string; nickname?: string; email?: string; role?: string }) =>
    http.post<LoginResponse>('/user/register', data),
  resetPassword: (data: { username: string; email: string; newPassword: string }) =>
    http.post<void>('/user/reset-password', data)
}

/** ========== 用户 ========== */
export const userApi = {
  profile: () => http.get<ProfileVO>('/user/profile'),
  updateProfile: (data: Partial<User>) => http.put<User>('/user/profile', data),
  addresses: () => http.get<Address[]>('/user/address'),
  createAddress: (data: Omit<Address, 'id'>) => http.post<Address>('/user/address', data),
  updateAddress: (id: string, data: Omit<Address, 'id'>) =>
    http.put<Address>(`/user/address/${id}`, data),
  deleteAddress: (id: string) => http.del<void>(`/user/address/${id}`),
  setDefaultAddress: (id: string) => http.put<Address>(`/user/address/${id}/default`),
  favorites: () => http.get<Product[]>('/user/favorites'),
  toggleFavorite: (productId: string) =>
    http.post<boolean>(`/user/favorite/${productId}`),
  history: (limit = 12) => http.get<Product[]>('/user/history', { limit })
}

/** ========== 商品 ========== */
export const productApi = {
  list: (params: Record<string, unknown>) =>
    http.get<PageResult<Product>>('/product/list', params),
  search: (params: Record<string, unknown>) =>
    http.get<PageResult<Product>>('/product/search', params),
  detail: (id: string) => http.get<Product>(`/product/${id}`),
  categories: () => http.get<Category[]>('/product/category'),
  related: (id: string) => http.get<Product[]>(`/product/${id}/related`),
  reviews: (id: string, params: { page?: number; size?: number }) =>
    http.get<PageResult<unknown>>(`/product/${id}/reviews`, params)
}

/** ========== 购物车 ========== */
export const cartApi = {
  summary: () => http.get<CartSummary>('/cart'),
  add: (productId: string, quantity = 1) =>
    http.post<unknown>('/cart', { productId, quantity }),
  update: (id: number, quantity: number) =>
    http.put<unknown>(`/cart/${id}`, { quantity }),
  remove: (id: number) => http.del<void>(`/cart/${id}`),
  select: (ids: number[] | null, selected: boolean) =>
    http.put<void>('/cart/select', { ids, selected })
}

/** ========== 订单 ========== */
export const orderApi = {
  create: (data: {
    productId?: string
    quantity?: number
    cartItemIds?: number[]
    addressId: string
    deliveryMethod?: string
    remark?: string
  }) => http.post<Order>('/order', data),
  list: (params: { status?: string; page?: number; size?: number }) =>
    http.get<PageResult<Order>>('/order/list', params),
  detail: (id: string) => http.get<Order>(`/order/${id}`),
  pay: (id: string) => http.put<Order>(`/order/${id}/pay`),
  cancel: (id: string) => http.put<Order>(`/order/${id}/cancel`),
  confirm: (id: string) => http.put<Order>(`/order/${id}/confirm`)
}

/** ========== AI 导购 Agent ========== */
export const agentApi = {
  chat: (data: { message: string; conversationId?: string }) =>
    http.post<ChatResponse>('/agent/chat', data),
  conversations: () => http.get<unknown[]>('/agent/conversations'),
  turns: (id: string) => http.get<unknown[]>(`/agent/conversations/${id}/turns`),
  deleteConversation: (id: string) => http.del<void>(`/agent/conversations/${id}`)
}

/** ========== 售后 ========== */
export const afterSaleApi = {
  create: (data: { orderId: string; type: string; reason: string }) =>
    http.post<unknown>('/after-sale', data),
  mine: () => http.get<unknown[]>('/after-sale')
}

/** ========== 上传 ========== */
export function uploadImage(filePath: string): Promise<{ url: string }> {
  return new Promise((resolve, reject) => {
    const token = uni.getStorageSync('sg_token')
    uni.uploadFile({
      url: 'http://localhost:8080/api/upload/image',
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        try {
          const body = JSON.parse(res.data)
          if (body.code === 0) {
            resolve(body.data)
          } else {
            reject(new Error(body.message || '上传失败'))
          }
        } catch {
          reject(new Error('上传响应解析失败'))
        }
      },
      fail: (err) => reject(new Error(err.errMsg || '上传失败'))
    })
  })
}
