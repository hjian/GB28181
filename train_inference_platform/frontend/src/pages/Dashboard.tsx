import React from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
} from '@mui/material';
import {
  Psychology as TrainingIcon,
  PlayArrow as InferenceIcon,
  ModelTraining as ModelIcon,
  VideoLibrary as VideoIcon,
  TrendingUp as TrendingUpIcon,
  Memory as MemoryIcon,
} from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

// 模拟数据
const performanceData = [
  { time: '00:00', cpu: 20, memory: 30, gpu: 10 },
  { time: '04:00', cpu: 25, memory: 35, gpu: 15 },
  { time: '08:00', cpu: 45, memory: 50, gpu: 30 },
  { time: '12:00', cpu: 60, memory: 65, gpu: 45 },
  { time: '16:00', cpu: 55, memory: 60, gpu: 40 },
  { time: '20:00', cpu: 40, memory: 45, gpu: 25 },
];

const Dashboard: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        系统仪表板
      </Typography>
      
      {/* 统计卡片 */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <TrainingIcon color="primary" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    训练任务
                  </Typography>
                  <Typography variant="h4">
                    12
                  </Typography>
                  <Chip label="3 运行中" color="success" size="small" />
                </Box>
              </Box>
            </CardContent>
            <CardActions>
              <Button size="small">查看详情</Button>
            </CardActions>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <InferenceIcon color="secondary" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    推理任务
                  </Typography>
                  <Typography variant="h4">
                    8
                  </Typography>
                  <Chip label="2 运行中" color="success" size="small" />
                </Box>
              </Box>
            </CardContent>
            <CardActions>
              <Button size="small">查看详情</Button>
            </CardActions>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <ModelIcon color="info" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    模型数量
                  </Typography>
                  <Typography variant="h4">
                    25
                  </Typography>
                  <Chip label="5 已部署" color="success" size="small" />
                </Box>
              </Box>
            </CardContent>
            <CardActions>
              <Button size="small">查看详情</Button>
            </CardActions>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <VideoIcon color="warning" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    视频流
                  </Typography>
                  <Typography variant="h4">
                    6
                  </Typography>
                  <Chip label="4 在线" color="success" size="small" />
                </Box>
              </Box>
            </CardContent>
            <CardActions>
              <Button size="small">查看详情</Button>
            </CardActions>
          </Card>
        </Grid>
      </Grid>

      {/* 性能监控图表 */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              系统性能监控
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={performanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="cpu" stroke="#8884d8" strokeWidth={2} />
                <Line type="monotone" dataKey="memory" stroke="#82ca9d" strokeWidth={2} />
                <Line type="monotone" dataKey="gpu" stroke="#ffc658" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
        
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              系统状态
            </Typography>
            <Box sx={{ mb: 2 }}>
              <Box display="flex" justifyContent="space-between" alignItems="center">
                <Typography>CPU使用率</Typography>
                <Typography variant="h6">45%</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" alignItems="center">
                <Typography>内存使用率</Typography>
                <Typography variant="h6">62%</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" alignItems="center">
                <Typography>GPU使用率</Typography>
                <Typography variant="h6">38%</Typography>
              </Box>
            </Box>
            
            <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
              最近活动
            </Typography>
            <Box>
              <Typography variant="body2" color="textSecondary">
                • 训练任务 "ResNet50" 已完成
              </Typography>
              <Typography variant="body2" color="textSecondary">
                • 新模型 "YOLOv8" 已部署
              </Typography>
              <Typography variant="body2" color="textSecondary">
                • 视频流 "Camera-01" 连接成功
              </Typography>
              <Typography variant="body2" color="textSecondary">
                • 推理任务 "Image-001" 处理完成
              </Typography>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;