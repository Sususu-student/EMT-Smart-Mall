// 类型定义 —— 从 Web 前端精简而来，小程序暂时只用到这些

export interface ApiResponse<T = unknown> {
  code: number
  message?: string
  data?: T
}

export interface PageResult<T> {
  list: T[]
  total: number
  page: number
  size: number
}

export interface LoginResponse {
  token: string
  user: User
}

export interface User {
  id: string
  username: string
  nickname?: string
  avatar?: string
  email?: string
  role?: string
  createdAt?: string
}

export interface Category {
  id: string
  name: string
  icon?: string
  parentId?: string
  children?: Category[]
}

export interface Product {
  id: string
  name: string
  price: number
  originalPrice?: number
  description?: string
  images?: ProductImage[]
  coverImage?: string
  categoryId?: string
  categoryName?: string
  brandName?: string
  stock?: number
  sales?: number
  status?: number
  attributes?: Record<string, unknown>
  createdAt?: string
}

export interface ProductImage {
  id?: string
  url: string
  sort?: number
}

export interface CartItem {
  id: number
  productId: string
  productName: string
  productPrice: number
  productImage?: string
  quantity: number
  selected?: boolean
  stock?: number
}

export interface CartSummary {
  items: CartItem[]
  totalPrice: number
  totalCount: number
  selectedPrice: number
  selectedCount: number
}

export interface Order {
  id: string
  status: string
  totalAmount: number
  payAmount?: number
  items: OrderItem[]
  address?: OrderAddress
  createdAt?: string
  paidAt?: string
  shippedAt?: string
  completedAt?: string
  remark?: string
  carrier?: string
  trackingNo?: string
}

export interface OrderItem {
  productId: string
  productName: string
  productImage?: string
  price: number
  quantity: number
}

export interface OrderAddress {
  name: string
  phone: string
  province?: string
  city?: string
  district?: string
  detail: string
}

export interface Address {
  id: string
  name: string
  phone: string
  province?: string
  city?: string
  district?: string
  detail: string
  isDefault?: boolean
}

export interface ChatResponse {
  reply: string
  conversationId?: string
  scenePlan?: unknown[]
  recommendedProducts?: Product[]
}

export interface ProfileVO {
  user: User
  addresses?: Address[]
  preferences?: unknown[]
}
