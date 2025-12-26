import {
  Box,
  Paper,
  Typography,
  List,
  ListItem,
  ListItemText,
} from '@mui/material'

export default function Settings() {
  return (
    <Box>
      <Paper
        elevation={0}
        sx={{
          mb: 3,
          p: 3,
          background: 'linear-gradient(135deg, #f97316 0%, #ef4444 100%)',
          color: 'white',
          borderRadius: 3,
        }}
      >
        <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
          ⚙️ Settings
        </Typography>
        <Typography variant="body1" sx={{ mb: 1, opacity: 0.95 }}>
          Configure your Analytics Hub preferences, notifications, and integrations.
        </Typography>
        <Typography variant="body2" sx={{ opacity: 0.9 }}>
          💡 <strong>What you can do:</strong> Manage API keys, configure alerts, set up integrations, and customize your dashboard experience.
        </Typography>
      </Paper>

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
        <Box sx={{ fontSize: '6rem', mb: 2 }}>🛠️</Box>
        <Typography variant="h4" sx={{ fontWeight: 600, mb: 2 }}>
          Configuration Panel Coming Soon
        </Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
          Customize your Analytics Hub to match your workflow and preferences.
        </Typography>
        <Box sx={{ maxWidth: '800px', mx: 'auto', textAlign: 'left' }}>
          <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
            Upcoming Settings:
          </Typography>
          <List>
            <ListItem>
              <ListItemText
                primary="• 🔑 API Key Management - Generate and manage access tokens"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 🔔 Notification Preferences - Configure alerts and emails"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 🎨 Dashboard Customization - Personalize your view"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 👥 Team & Access Control - Manage user permissions"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 🔗 Integration Setup - Connect with external tools"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 📊 Data Retention Policies - Control how long data is kept"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 🌍 Timezone & Localization - Set your preferences"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
          </List>
        </Box>
      </Paper>
    </Box>
  )
}
