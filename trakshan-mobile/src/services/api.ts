import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem('accessToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authService = {
  register: async (email: string, password: string, fullName: string) => {
    const response = await api.post('/auth/register', { email, password, full_name: fullName });
    if (response.data.access_token) {
      await AsyncStorage.setItem('accessToken', response.data.access_token);
    }
    return response.data;
  },

  login: async (email: string, password: string) => {
    const response = await api.post('/auth/login', { email, password });
    if (response.data.access_token) {
      await AsyncStorage.setItem('accessToken', response.data.access_token);
    }
    return response.data;
  },

  logout: async () => {
    await AsyncStorage.removeItem('accessToken');
  },
};

export const restaurantService = {
  getAll: async (skip = 0, limit = 20) => {
    const response = await api.get(`/restaurants/?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  getById: async (id: number) => {
    const response = await api.get(`/restaurants/${id}`);
    return response.data;
  },

  getTables: async (restaurantId: number) => {
    const response = await api.get(`/restaurants/${restaurantId}/tables`);
    return response.data;
  },

  getAIInsights: async (restaurantId: number) => {
    const response = await api.get(`/restaurants/${restaurantId}/ai-insights`);
    return response.data;
  },
};

export const reservationService = {
  create: async (tableId: number, reservationDate: string, partySize: number, specialRequests?: string, source = 'direct') => {
    const response = await api.post('/reservations/', {
      table_id: tableId,
      reservation_date: reservationDate,
      party_size: partySize,
      special_requests: specialRequests,
      source,
    });
    return response.data;
  },

  getMyReservations: async () => {
    const response = await api.get('/reservations/my-reservations');
    return response.data;
  },

  getRestaurantReservations: async (restaurantId: number, date?: string) => {
    const params = date ? { date } : {};
    const response = await api.get(`/reservations/restaurant/${restaurantId}`, { params });
    return response.data;
  },

  updateStatus: async (reservationId: number, status: string) => {
    const response = await api.put(`/reservations/${reservationId}/status`, null, {
      params: { status },
    });
    return response.data;
  },
};

export const paymentService = {
  create: async (reservationId: number, amount: number, paymentMethod: string, splitDetails?: any) => {
    const response = await api.post('/payments/', {
      reservation_id: reservationId,
      amount,
      payment_method: paymentMethod,
      split_details: splitDetails,
    });
    return response.data;
  },

  getMyPayments: async () => {
    const response = await api.get('/payments/my-payments');
    return response.data;
  },

  getReservationPayments: async (reservationId: number) => {
    const response = await api.get(`/payments/reservation/${reservationId}`);
    return response.data;
  },
};

export default api;
