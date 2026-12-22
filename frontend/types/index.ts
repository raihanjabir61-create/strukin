export interface User {
  id: number;
  name: string;
  email: string;
  created_at: string;
}

export interface Category {
  id: number;
  user_id: number | null;
  name: string;
  description: string | null;
}

export interface ExtractedItem {
  item_name: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
  suggested_category: string;
}

export interface GradingSummary {
  grade: "A" | "B" | "C" | "D";
  similarity_score: number;
  notes: string;
}

export interface ReceiptUploadResponse {
  receipt_id: number;
  processing_status: string;
  source_type: string;
  fallback_activated: boolean;
  ocr_text: string | null;
  extracted_data: {
    store_name: string;
    transaction_date: string | null;
    items: ExtractedItem[];
    items_subtotal?: string;
    discount_amount?: string;
    tax_amount?: string;
    service_charge?: string;
    other_charges?: string;
    rounding_amount?: string;
    total_amount: string;
    receipt_total?: string | null;
    printed_subtotal?: string | null;
    tax_included?: boolean;
    unidentified_fields?: string[];
    needs_user_review: boolean;
    warnings: string[];
  } | null;
  evaluation: GradingSummary | null;
}

export interface TransactionItem {
  id?: number;
  item_name: string;
  quantity: number;
  unit_price: number | string;
  subtotal?: number | string;
}

export interface Transaction {
  id: number;
  user_id: number;
  receipt_id: number | null;
  category_id: number;
  category_name: string | null;
  transaction_date: string;
  store_name: string;
  items_subtotal?: string;
  discount_amount?: string;
  tax_amount?: string;
  service_charge?: string;
  other_charges?: string;
  rounding_amount?: string;
  total_amount: string;
  grand_total?: string;
  notes: string | null;
  created_at: string;
  updated_at: string;
  items: TransactionItem[];
}

export interface DashboardSummary {
  month: number | null;
  year: number | null;
  total_expense: string;
  transaction_count: number;
  average_expense: string;
}

export interface CategoryBreakdownItem {
  category_id: number;
  category_name: string;
  total_amount: string;
  transaction_count: number;
}
