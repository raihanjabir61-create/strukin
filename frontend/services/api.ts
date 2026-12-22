import type {
  Category,
  CategoryBreakdownItem,
  DashboardSummary,
  ReceiptUploadResponse,
  Transaction,
  User,
} from "@/types";

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("strukin_token");
}

export function setToken(token: string): void {
  if (typeof window !== "undefined") {
    localStorage.setItem("strukin_token", token);
  }
}

export function clearToken(): void {
  if (typeof window !== "undefined") {
    localStorage.removeItem("strukin_token");
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers || {});
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ message: "Terjadi kesalahan pada server" }));
    throw new Error(err.message || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  register: (payload: { name: string; email: string; password: string }) =>
    request<{ access_token: string; user: User }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: (payload: { email: string; password: string }) =>
    request<{ access_token: string; user: User }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  me: () => request<User>("/api/auth/me"),

  getCategories: () => request<Category[]>("/api/categories"),

  uploadReceipt: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<ReceiptUploadResponse>("/api/receipts/upload", {
      method: "POST",
      body: formData,
    });
  },

  getReceiptResult: (id: number | string) =>
    request<ReceiptUploadResponse>(`/api/receipts/${id}/result`),

  confirmReceipt: (
    id: number | string,
    payload: {
      category_id: number;
      store_name: string;
      transaction_date: string;
      notes?: string;
      discount_amount?: number;
      tax_amount?: number;
      service_charge?: number;
      other_charges?: number;
      rounding_amount?: number;
      tax_included?: boolean;
      items: { item_name: string; quantity: number; unit_price: number }[];
    }
  ) =>
    request<Transaction>(`/api/receipts/${id}/confirm`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getTransactions: (params?: { month?: number; year?: number; category_id?: number }) => {
    const qs = new URLSearchParams();
    if (params?.month) qs.set("month", String(params.month));
    if (params?.year) qs.set("year", String(params.year));
    if (params?.category_id) qs.set("category_id", String(params.category_id));
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<Transaction[]>(`/api/transactions${suffix}`);
  },

  getTransaction: (id: number | string) => request<Transaction>(`/api/transactions/${id}`),

  createTransaction: (payload: {
    category_id: number;
    transaction_date: string;
    store_name: string;
    notes?: string;
    items: { item_name: string; quantity: number; unit_price: number }[];
  }) =>
    request<Transaction>("/api/transactions", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateTransaction: (
    id: number | string,
    payload: Partial<{
      category_id: number;
      transaction_date: string;
      store_name: string;
      notes: string;
      items: { item_name: string; quantity: number; unit_price: number }[];
    }>
  ) =>
    request<Transaction>(`/api/transactions/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  deleteTransaction: (id: number | string) =>
    request<{ message: string }>(`/api/transactions/${id}`, { method: "DELETE" }),

  getDashboardSummary: (month?: number, year?: number) => {
    const qs = new URLSearchParams();
    if (month) qs.set("month", String(month));
    if (year) qs.set("year", String(year));
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<DashboardSummary>(`/api/dashboard/summary${suffix}`);
  },

  getDashboardCategories: (month?: number, year?: number) => {
    const qs = new URLSearchParams();
    if (month) qs.set("month", String(month));
    if (year) qs.set("year", String(year));
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<CategoryBreakdownItem[]>(`/api/dashboard/categories${suffix}`);
  },

  getMonthlyReport: (month: number, year: number) =>
    request<{
      month: number;
      year: number;
      summary: DashboardSummary;
      by_category: CategoryBreakdownItem[];
      recent_transactions: Array<{
        id: number;
        transaction_date: string;
        store_name: string;
        category_name: string;
        total_amount: string;
      }>;
    }>(`/api/reports/monthly?month=${month}&year=${year}`),
};

export function formatRupiah(value: string | number): string {
  const num = Number(value || 0);
  return new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0,
  }).format(num);
}
