import { useQuery } from '@tanstack/react-query'
import {
  Box,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  Alert,
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Tooltip,
  alpha,
  useTheme,
} from '@mui/material'
import {
  TrendingUp,
  People,
  Timeline,
  Business,
  ArrowUpward,
  ArrowDownward,
} from '@mui/icons-material'
import { analyticsApi } from '@/services/api'
import { DashboardOverview } from '@/types'
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts'
import { format, parseISO } from 'date-fns'
import WelcomeBanner from '@/components/WelcomeBanner'

export default function Dashboard() {
  const theme = useTheme()
  const { data, isLoading, error } = useQuery<DashboardOverview>({
    queryKey: ['dashboard'],
    queryFn: async () => {
      const response = await analyticsApi.getDashboard()
      return response.data
    },
  })

  if (isLoading) {
    return (
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          minHeight: '400px',
        }}
      >
        <CircularProgress size={60} sx={{ mb: 2 }} />
        <Typography variant="h6" gutterBottom>
          Loading your dashboard...
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Gathering analytics data from all applications
        </Typography>
      </Box>
    )
  }

  if (error) {
    return (
      <Alert
        severity="error"
        icon={<Typography sx={{ fontSize: '2rem' }}>⚠️</Typography>}
        action={
          <Button color="inherit" size="small" onClick={() => window.location.reload()}>
            Try Again
          </Button>
        }
        sx={{ mb: 3 }}
      >
        <Typography variant="h6" gutterBottom>
          Failed to Load Dashboard
        </Typography>
        <Typography variant="body2" gutterBottom>
          We couldn't retrieve your analytics data. This might be due to:
        </Typography>
        <Box component="ul" sx={{ pl: 2, m: 0 }}>
          <li>Backend server is not running</li>
          <li>Database connection issues</li>
          <li>Network connectivity problems</li>
        </Box>
      </Alert>
    )
  }

  if (!data) return null

  const stats = [
    {
      name: 'Events Today',
      description: 'Total tracked actions across all applications today',
      value: data.total_events_today.toLocaleString(),
      change: '+12.5%',
      trend: 'up',
      icon: Timeline,
      color: 'primary',
    },
    {
      name: 'Active Users',
      description: 'Unique users who performed actions today',
      value: data.active_users_today.toLocaleString(),
      change: '+5.2%',
      trend: 'up',
      icon: People,
      color: 'success',
    },
    {
      name: 'Active Accounts',
      description: 'Organizations using your applications',
      value: data.active_accounts.toLocaleString(),
      change: '+2.1%',
      trend: 'up',
      icon: Business,
      color: 'secondary',
    },
    {
      name: 'Events This Month',
      description: 'Total events tracked since the start of this month',
      value: data.total_events_this_month.toLocaleString(),
      change: '+18.7%',
      trend: 'up',
      icon: TrendingUp,
      color: 'warning',
    },
  ]

  const activityData = data.recent_activity.map((point) => ({
    date: format(parseISO(point.timestamp), 'MMM dd'),
    events: point.value,
  }))

  return (
    <Box>
      {/* Welcome Banner */}
      <WelcomeBanner />

      {/* Header */}
      <Paper
        elevation={0}
        sx={{
          mb: 3,
          p: 3,
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          borderRadius: 3,
        }}
      >
        <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
          📊 Dashboard Overview
        </Typography>
        <Typography variant="body1" sx={{ mb: 1, opacity: 0.95 }}>
          Welcome to your Analytics Hub! This dashboard shows real-time insights across all your applications.
        </Typography>
        <Typography variant="body2" sx={{ opacity: 0.9 }}>
          💡 <strong>What you'll see here:</strong> Today's activity, user engagement, trending applications, and 7-day performance charts.
        </Typography>
      </Paper>

      {/* Stats Grid */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: {
            xs: '1fr',
            sm: 'repeat(2, 1fr)',
            lg: 'repeat(4, 1fr)',
          },
          gap: 3,
          mb: 3,
        }}
      >
        {stats.map((stat) => {
          const Icon = stat.icon
          const TrendIcon = stat.trend === 'up' ? ArrowUpward : ArrowDownward
          const colorMap: Record<string, string> = {
            primary: theme.palette.primary.main,
            success: theme.palette.success.main,
            secondary: theme.palette.secondary.main,
            warning: theme.palette.warning.main,
          }

          return (
            <Tooltip title={stat.description} arrow key={stat.name}>
              <Card
                elevation={2}
                sx={{
                  height: '100%',
                  transition: 'all 0.3s',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: 6,
                  },
                }}
              >
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                      <Box
                        sx={{
                          p: 1.5,
                          borderRadius: 2,
                          bgcolor: alpha(colorMap[stat.color], 0.1),
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                        }}
                      >
                        <Icon sx={{ color: colorMap[stat.color], fontSize: 32 }} />
                      </Box>
                      <Chip
                        icon={<TrendIcon />}
                        label={stat.change}
                        color={stat.trend === 'up' ? 'success' : 'error'}
                        size="small"
                      />
                    </Box>
                    <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
                      {stat.value}
                    </Typography>
                    <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 0.5 }}>
                      {stat.name}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {stat.description}
                    </Typography>
                  </CardContent>
                </Card>
              </Tooltip>
          )
        })}
      </Box>

      {/* Activity Chart */}
      <Paper elevation={2} sx={{ p: 3, mb: 3, borderRadius: 2 }}>
        <Box sx={{ mb: 3 }}>
          <Typography variant="h5" sx={{ fontWeight: 600, mb: 1 }}>
            📈 Recent Activity Trend
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Track your daily event volume over the past 7 days. Hover over the chart for detailed numbers.
          </Typography>
        </Box>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={activityData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <RechartsTooltip />
            <Legend />
            <Line
              type="monotone"
              dataKey="events"
              stroke="#2563eb"
              strokeWidth={3}
              name="Events"
              dot={{ r: 6 }}
              activeDot={{ r: 8 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </Paper>

      {/* Top Applications Chart */}
      <Paper elevation={2} sx={{ p: 3, mb: 3, borderRadius: 2 }}>
        <Box sx={{ mb: 3 }}>
          <Typography variant="h5" sx={{ fontWeight: 600, mb: 1 }}>
            🏆 Top Performing Applications
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Compare your applications by total events and unique users. Blue bars show events, green bars show users.
          </Typography>
        </Box>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data.top_apps}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="app_name" />
            <YAxis />
            <RechartsTooltip />
            <Legend />
            <Bar dataKey="total_events" fill="#2563eb" name="Total Events" radius={[8, 8, 0, 0]} />
            <Bar dataKey="unique_users" fill="#10b981" name="Unique Users" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Paper>

      {/* Application Details Table */}
      <Paper elevation={2} sx={{ borderRadius: 2, overflow: 'hidden' }}>
        <Box sx={{ p: 3, pb: 2 }}>
          <Typography variant="h5" sx={{ fontWeight: 600, mb: 1 }}>
            📋 Detailed Application Metrics
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Full breakdown of each application's performance including events, users, accounts, and active days.
          </Typography>
        </Box>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <Tooltip title="The name and code of your application" arrow>
                  <TableCell sx={{ fontWeight: 600 }}>Application</TableCell>
                </Tooltip>
                <Tooltip title="Total number of actions/events tracked" arrow>
                  <TableCell sx={{ fontWeight: 600 }}>Total Events</TableCell>
                </Tooltip>
                <Tooltip title="Number of different users who used this app" arrow>
                  <TableCell sx={{ fontWeight: 600 }}>Unique Users</TableCell>
                </Tooltip>
                <Tooltip title="Number of organizations using this app" arrow>
                  <TableCell sx={{ fontWeight: 600 }}>Accounts</TableCell>
                </Tooltip>
                <Tooltip title="Days with recorded activity" arrow>
                  <TableCell sx={{ fontWeight: 600 }}>Active Days</TableCell>
                </Tooltip>
              </TableRow>
            </TableHead>
            <TableBody>
              {data.top_apps.map((app) => (
                <TableRow
                  key={app.app_code}
                  sx={{
                    '&:hover': {
                      bgcolor: 'action.hover',
                    },
                  }}
                >
                  <TableCell>
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>
                      {app.app_name}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {app.app_code}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2">
                      {app.total_events.toLocaleString()}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2">
                      {app.unique_users.toLocaleString()}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2">
                      {app.unique_accounts.toLocaleString()}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2">{app.active_days}</Typography>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>
    </Box>
  )
}
