export type UserRole = "CUSTOMER" | "ADMIN";

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface UserCreate {
  name: string;
  email: string;
  password: string;
}

export interface UserLogin {
  email: string;
  password: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export interface Service {
  id: string;
  name: string;
  description: string | null;
  price: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ServiceCreate {
  name: string;
  description?: string;
  price: number;
  is_active?: boolean;
}

export interface ServiceUpdate {
  name?: string;
  description?: string;
  price?: number;
  is_active?: boolean;
}

export interface ServiceListResponse {
  items: Service[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface Booking {
  id: string;
  user_id: string;
  service_id: string;
  booking_date: string;
  details: string | null;
  total_price: string;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface BookingCreate {
  service_id: string;
  booking_date: string;
  details?: string;
}

export interface BookingUpdate {
  status: string;
}

export interface BookingListResponse {
  items: Booking[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}

export interface AuthContextType extends AuthState {
  login: (credentials: UserLogin) => Promise<Token>;
  register: (userData: UserCreate) => Promise<User>;
  logout: () => void;
}
