export interface User {
  id: number;
  email: string;
  full_name: string;
  role_name: "admin" | "radiologist" | "healthcare_professional" | string;
  role_display_name: string;
  department: string;
  license_number: string;
  is_active: boolean;
  created_at: string;
  last_login?: string | null;
}

export interface Patient {
  id: number;
  patient_uid: string;
  full_name: string;
  date_of_birth: string | null;
  age: number | null;
  gender: string;
  contact_phone: string;
  contact_email: string;
  blood_group: string;
  medical_history: string;
  allergies: string;
  is_synthetic: boolean;
  created_at: string;
  updated_at: string;
  examination_count: number;
}

export interface PatientInput {
  full_name: string;
  date_of_birth?: string | null;
  age?: number | null;
  gender: string;
  contact_phone: string;
  contact_email: string;
  blood_group: string;
  medical_history: string;
  allergies: string;
  is_synthetic?: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}
