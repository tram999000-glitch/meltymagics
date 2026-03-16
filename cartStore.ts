export interface User {
  id: number;
  username: string;
  email: string;
  phone: string;
  full_name: string;
  role: 'customer' | 'restaurant' | 'delivery' | 'admin';
  avatar_url?: string;
  is_verified: boolean;
  is_active: boolean;
  rating: number;
  created_at: string;
}

export interface Restaurant {
  id: number;
  name: string;
  description: string;
  cuisine_type: string;
  city: string;
  rating: number;
  total_reviews: number;
  delivery_time: number;
  delivery_fee: number;
  minimum_order: number;
  logo_url?: string;
  banner_url?: string;
}

export interface MenuItem {
  id: number;
  name: string;
  description: string;
  category: string;
  base_price: number;
  current_price: number;
  discount_percentage: number;
  image_url?: string;
  is_available: boolean;
  rating: number;
}

export interface CartItem {
  menu_item_id: number;
  quantity: number;
  special_instructions?: string;
}

export interface Order {
  id: number;
  order_number: string;
  restaurant_id: number;
  subtotal: number;
  delivery_fee: number;
  tax: number;
  discount: number;
  total_amount: number;
  status: 'pending' | 'confirmed' | 'preparing' | 'ready' | 'out_for_delivery' | 'delivered';
  payment_status: 'pending' | 'completed' | 'failed';
  payment_method: string;
  delivery_address: string;
  estimated_delivery_time: string;
  actual_delivery_time?: string;
  created_at: string;
}

export interface PromoCode {
  code: string;
  discount_value: number;
  discount_type: 'percentage' | 'fixed' | 'free_delivery';
}