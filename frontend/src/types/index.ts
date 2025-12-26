export interface DashboardOverview {
  total_events_today: number
  total_events_this_week: number
  total_events_this_month: number
  active_users_today: number
  active_users_this_week: number
  active_users_this_month: number
  total_accounts: number
  active_accounts: number
  top_apps: AppUsageStats[]
  recent_activity: TimeSeriesDataPoint[]
}

export interface AppUsageStats {
  app_code: string
  app_name: string
  total_events: number
  unique_users: number
  unique_accounts: number
  active_days: number
  growth_rate?: number
}

export interface TimeSeriesDataPoint {
  timestamp: string
  value: number
  metadata?: Record<string, any>
}

export interface FeatureUsageStats {
  feature_name: string
  usage_count: number
  unique_users: number
  percentage: number
}

export interface UserActivityStats {
  user_id: string
  email: string
  display_name?: string
  total_events: number
  active_days: number
  last_activity: string
  favorite_apps: string[]
}

export interface AccountActivityStats {
  account_id: string
  account_name: string
  subscription_tier?: string
  total_events: number
  active_users: number
  active_days: number
}

export interface Application {
  id: string
  app_code: string
  app_name: string
  description?: string
  api_endpoint?: string
  is_active: boolean
  metadata: Record<string, any>
  created_at: string
  updated_at: string
  event_type_count?: number
}

export interface EventType {
  id: string
  app_id: string
  event_code: string
  event_name: string
  event_category?: string
  description?: string
  schema_definition?: Record<string, any>
  is_active: boolean
  created_at: string
  updated_at: string
  app_code?: string
  app_name?: string
}
