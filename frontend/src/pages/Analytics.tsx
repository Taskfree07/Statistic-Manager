import {
  Box,
  Paper,
  Typography,
  List,
  ListItem,
  ListItemText,
} from '@mui/material'

export default function Analytics() {
  return (
    <Box>
      <Paper
        elevation={0}
        sx={{
          mb: 3,
          p: 3,
          background: 'linear-gradient(135deg, #10b981 0%, #14b8a6 100%)',
          color: 'white',
          borderRadius: 3,
        }}
      >
        <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
          📊 Advanced Analytics
        </Typography>
        <Typography variant="body1" sx={{ mb: 1, opacity: 0.95 }}>
          Deep dive into detailed metrics, custom reports, and data insights.
        </Typography>
        <Typography variant="body2" sx={{ opacity: 0.9 }}>
          💡 <strong>What's coming:</strong> Custom date ranges, cohort analysis, funnel reports, retention metrics, and export capabilities.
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
        <Box sx={{ fontSize: '6rem', mb: 2 }}>🚀</Box>
        <Typography variant="h4" sx={{ fontWeight: 600, mb: 2 }}>
          Advanced Features Coming Soon
        </Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
          We're building powerful analytics tools to help you understand your data better.
        </Typography>
        <Box sx={{ maxWidth: '800px', mx: 'auto', textAlign: 'left' }}>
          <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
            Planned Features:
          </Typography>
          <List>
            <ListItem>
              <ListItemText
                primary="• 📅 Custom date range filtering and comparison"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 👥 User cohort analysis and segmentation"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 🔄 Conversion funnel visualization"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 📈 Retention and engagement metrics"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 📊 Custom report builder"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 📤 Export data to CSV/Excel"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
            <ListItem>
              <ListItemText
                primary="• 🎯 Goal tracking and KPI monitoring"
                primaryTypographyProps={{ variant: 'body2', color: 'text.secondary' }}
              />
            </ListItem>
          </List>
        </Box>
      </Paper>
    </Box>
  )
}
