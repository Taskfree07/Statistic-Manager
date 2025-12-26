import { useState, useEffect } from 'react'
import {
  Box,
  Typography,
  IconButton,
  Collapse,
  List,
  ListItem,
  ListItemText,
  Paper,
} from '@mui/material'
import {
  Close as CloseIcon,
  Lightbulb as LightbulbIcon,
} from '@mui/icons-material'

export default function WelcomeBanner() {
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    const hasSeenBanner = localStorage.getItem('hasSeenWelcomeBanner')
    if (!hasSeenBanner) {
      setIsVisible(true)
    }
  }, [])

  const handleDismiss = () => {
    setIsVisible(false)
    localStorage.setItem('hasSeenWelcomeBanner', 'true')
  }

  return (
    <Collapse in={isVisible}>
      <Paper
        elevation={3}
        sx={{
          mb: 3,
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          overflow: 'hidden',
        }}
      >
        <Box sx={{ p: 3 }}>
          <Box sx={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'flex-start', flex: 1 }}>
              <Box
                sx={{
                  bgcolor: 'rgba(255, 255, 255, 0.2)',
                  borderRadius: 2,
                  p: 1.5,
                  mr: 2,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <LightbulbIcon sx={{ fontSize: 32 }} />
              </Box>
              <Box sx={{ flex: 1 }}>
                <Typography variant="h5" sx={{ fontWeight: 700, mb: 1 }}>
                  👋 Welcome to Analytics Hub!
                </Typography>
                <Typography variant="body2" sx={{ opacity: 0.95, mb: 2 }}>
                  Your central command center for tracking usage across all your applications.
                </Typography>
                <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
                  Quick Start Guide:
                </Typography>
                <List dense sx={{ pl: 2 }}>
                  <ListItem sx={{ py: 0.5, px: 0 }}>
                    <ListItemText
                      primary="• Dashboard - See today's activity and trending apps at a glance"
                      primaryTypographyProps={{ variant: 'body2', sx: { opacity: 0.95 } }}
                    />
                  </ListItem>
                  <ListItem sx={{ py: 0.5, px: 0 }}>
                    <ListItemText
                      primary="• Applications - Manage which apps are being tracked"
                      primaryTypographyProps={{ variant: 'body2', sx: { opacity: 0.95 } }}
                    />
                  </ListItem>
                  <ListItem sx={{ py: 0.5, px: 0 }}>
                    <ListItemText
                      primary="• Analytics - Dive deep into detailed metrics (coming soon)"
                      primaryTypographyProps={{ variant: 'body2', sx: { opacity: 0.95 } }}
                    />
                  </ListItem>
                  <ListItem sx={{ py: 0.5, px: 0 }}>
                    <ListItemText
                      primary="• Help Button - Click the blue button (bottom-right) anytime for definitions"
                      primaryTypographyProps={{ variant: 'body2', sx: { opacity: 0.95 } }}
                    />
                  </ListItem>
                </List>
                <Box
                  sx={{
                    mt: 2,
                    p: 2,
                    bgcolor: 'rgba(255, 255, 255, 0.1)',
                    borderRadius: 2,
                    border: '1px solid rgba(255, 255, 255, 0.2)',
                  }}
                >
                  <Typography variant="body2" sx={{ fontWeight: 600 }}>
                    📊 What is an "Event"?
                  </Typography>
                  <Typography variant="body2" sx={{ opacity: 0.9, mt: 0.5 }}>
                    Any action tracked in your apps - like clicks, views, or completions.
                  </Typography>
                </Box>
              </Box>
            </Box>
            <IconButton
              onClick={handleDismiss}
              sx={{
                color: 'white',
                '&:hover': {
                  bgcolor: 'rgba(255, 255, 255, 0.2)',
                },
              }}
            >
              <CloseIcon />
            </IconButton>
          </Box>
        </Box>
      </Paper>
    </Collapse>
  )
}
