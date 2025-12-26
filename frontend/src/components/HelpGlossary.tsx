import { useState } from 'react'
import {
  Fab,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  List,
  ListItem,
  ListItemText,
  Alert,
  IconButton,
  Divider,
  Paper,
} from '@mui/material'
import {
  HelpOutline as HelpIcon,
  Close as CloseIcon,
  Lightbulb as LightbulbIcon,
} from '@mui/icons-material'

export default function HelpGlossary() {
  const [isOpen, setIsOpen] = useState(false)

  const terms = [
    {
      term: "Event",
      definition: "Any action tracked in your applications, such as button clicks, page views, or feature usage."
    },
    {
      term: "Active User",
      definition: "A unique user who has performed at least one event in the specified time period."
    },
    {
      term: "Account",
      definition: "An organization or company that uses your applications. One account can have multiple users."
    },
    {
      term: "Application",
      definition: "A separate tool or service (like Resume Formatter or Recruiter Suite) that sends usage data to the Analytics Hub."
    },
    {
      term: "Event Type",
      definition: "A category of event, such as 'resume_formatted', 'user_login', or 'report_generated'."
    },
    {
      term: "Active Days",
      definition: "The number of days with at least one recorded event for a particular application."
    },
    {
      term: "Unique Users",
      definition: "The count of distinct users, each counted only once regardless of how many events they generated."
    },
  ]

  return (
    <>
      {/* Help Button */}
      <Fab
        color="primary"
        aria-label="help"
        onClick={() => setIsOpen(true)}
        sx={{
          position: 'fixed',
          bottom: 24,
          right: 24,
          zIndex: 1000,
        }}
      >
        <HelpIcon />
      </Fab>

      {/* Glossary Dialog */}
      <Dialog
        open={isOpen}
        onClose={() => setIsOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle
          sx={{
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <Box>
            <Typography variant="h5" sx={{ fontWeight: 700, display: 'flex', alignItems: 'center' }}>
              📚 Analytics Glossary
            </Typography>
            <Typography variant="body2" sx={{ opacity: 0.9, mt: 0.5 }}>
              Understanding your analytics data
            </Typography>
          </Box>
          <IconButton
            onClick={() => setIsOpen(false)}
            sx={{ color: 'white' }}
          >
            <CloseIcon />
          </IconButton>
        </DialogTitle>

        <DialogContent sx={{ pt: 3 }}>
          <List>
            {terms.map((item, index) => (
              <Paper
                key={index}
                elevation={0}
                sx={{
                  mb: 2,
                  p: 2,
                  borderLeft: 4,
                  borderColor: 'primary.main',
                  bgcolor: 'grey.50',
                }}
              >
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 1 }}>
                  {item.term}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {item.definition}
                </Typography>
              </Paper>
            ))}
          </List>

          <Divider sx={{ my: 2 }} />

          <Alert
            icon={<LightbulbIcon />}
            severity="info"
            sx={{ mb: 2 }}
          >
            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
              💡 Quick Tips
            </Typography>
            <List dense>
              <ListItem sx={{ py: 0, px: 0 }}>
                <ListItemText
                  primary="• Hover over chart elements to see detailed information"
                  primaryTypographyProps={{ variant: 'body2' }}
                />
              </ListItem>
              <ListItem sx={{ py: 0, px: 0 }}>
                <ListItemText
                  primary="• Click column headers in tables to sort data"
                  primaryTypographyProps={{ variant: 'body2' }}
                />
              </ListItem>
              <ListItem sx={{ py: 0, px: 0 }}>
                <ListItemText
                  primary="• Use the navigation menu on the left to explore different sections"
                  primaryTypographyProps={{ variant: 'body2' }}
                />
              </ListItem>
              <ListItem sx={{ py: 0, px: 0 }}>
                <ListItemText
                  primary="• Check the Dashboard for a quick overview, Analytics for deep dives"
                  primaryTypographyProps={{ variant: 'body2' }}
                />
              </ListItem>
            </List>
          </Alert>
        </DialogContent>

        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button
            variant="contained"
            onClick={() => setIsOpen(false)}
            fullWidth
            size="large"
          >
            Got it, thanks!
          </Button>
        </DialogActions>
      </Dialog>
    </>
  )
}
