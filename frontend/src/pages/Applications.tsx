import { useQuery } from '@tanstack/react-query'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  IconButton,
  Chip,
  Paper,
  CircularProgress,
  Tooltip,
} from '@mui/material'
import {
  Add as AddIcon,
  Visibility as VisibilityIcon,
  Settings as SettingsIcon,
  CheckCircle as CheckCircleIcon,
  Circle as CircleIcon,
} from '@mui/icons-material'
import { applicationsApi } from '@/services/api'
import { Application } from '@/types'

export default function Applications() {
  const { data: applications, isLoading } = useQuery<Application[]>({
    queryKey: ['applications'],
    queryFn: async () => {
      const response = await applicationsApi.list()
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
          Loading applications...
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Fetching your tracked applications
        </Typography>
      </Box>
    )
  }

  return (
    <Box>
      {/* Header */}
      <Paper
        elevation={0}
        sx={{
          mb: 3,
          p: 3,
          background: 'linear-gradient(135deg, #a855f7 0%, #ec4899 100%)',
          color: 'white',
          borderRadius: 3,
        }}
      >
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <Box sx={{ flex: 1 }}>
            <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
              📱 Applications
            </Typography>
            <Typography variant="body1" sx={{ mb: 1, opacity: 0.95 }}>
              Manage and monitor all applications being tracked by the Analytics Hub.
            </Typography>
            <Typography variant="body2" sx={{ opacity: 0.9 }}>
              💡 <strong>What is an Application?</strong> Each application represents a separate tool or service (like Resume Formatter, Recruiter Suite) that sends usage data to this hub.
            </Typography>
          </Box>
          <Tooltip title="Register a new application to start tracking its analytics" arrow>
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              sx={{
                bgcolor: 'white',
                color: 'secondary.main',
                '&:hover': {
                  bgcolor: 'grey.100',
                },
              }}
            >
              Add New Application
            </Button>
          </Tooltip>
        </Box>
      </Paper>

      {/* Applications Grid */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: {
            xs: '1fr',
            sm: 'repeat(2, 1fr)',
            lg: 'repeat(3, 1fr)',
          },
          gap: 3,
        }}
      >
        {applications?.map((app) => (
          <Card
            key={app.id}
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
                  <Box>
                    <Typography variant="h6" sx={{ fontWeight: 600 }}>
                      {app.app_name}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {app.app_code}
                    </Typography>
                  </Box>
                  <Box sx={{ display: 'flex', gap: 0.5 }}>
                    <Tooltip title="View detailed analytics for this application" arrow>
                      <IconButton size="small" color="primary">
                        <VisibilityIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Configure application settings" arrow>
                      <IconButton size="small" color="primary">
                        <SettingsIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                  </Box>
                </Box>

                {app.description && (
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    {app.description}
                  </Typography>
                )}

                <Box sx={{ pt: 2, borderTop: 1, borderColor: 'divider' }}>
                  <Tooltip title="Number of different event types tracked for this app" arrow>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2" color="text.secondary">
                        📊 Event Types
                      </Typography>
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>
                        {app.event_type_count || 0}
                      </Typography>
                    </Box>
                  </Tooltip>
                  <Tooltip title="Whether this application is currently tracking events" arrow>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">
                        🔌 Status
                      </Typography>
                      <Chip
                        icon={app.is_active ? <CheckCircleIcon /> : <CircleIcon />}
                        label={app.is_active ? 'Active' : 'Inactive'}
                        color={app.is_active ? 'success' : 'default'}
                        size="small"
                      />
                    </Box>
                  </Tooltip>
                </Box>
              </CardContent>
            </Card>
        ))}
      </Box>

      {applications?.length === 0 && (
        <Paper
          elevation={0}
          sx={{
            p: 6,
            textAlign: 'center',
            border: 2,
            borderStyle: 'dashed',
            borderColor: 'divider',
          }}
        >
          <Typography sx={{ fontSize: '4rem', mb: 2 }}>📱</Typography>
          <Typography variant="h5" sx={{ fontWeight: 600, mb: 1 }}>
            No Applications Yet
          </Typography>
          <Typography variant="body1" color="text.secondary" sx={{ mb: 2 }}>
            Get started by adding your first application to begin tracking analytics.
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Applications can include web apps, mobile apps, or any service that generates usage events.
          </Typography>
        </Paper>
      )}
    </Box>
  )
}
