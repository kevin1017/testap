import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Spin } from 'antd';
import AppLayout from './components/Layout/AppLayout';
import PrivateRoute from './components/common/PrivateRoute';

const Login = lazy(() => import('./pages/Login'));
const Dashboard = lazy(() => import('./pages/Dashboard'));
const DatasetList = lazy(() => import('./pages/datasets/DatasetList'));
const DatasetDetail = lazy(() => import('./pages/datasets/DatasetDetail'));
const MachineList = lazy(() => import('./pages/machines/MachineList'));
const MachineDetail = lazy(() => import('./pages/machines/MachineDetail'));
const PipelineList = lazy(() => import('./pages/pipelines/PipelineList'));
const PipelineEditor = lazy(() => import('./pages/pipelines/PipelineEditor'));
const TaskList = lazy(() => import('./pages/tasks/TaskList'));
const TaskDetail = lazy(() => import('./pages/tasks/TaskDetail'));
const ReportList = lazy(() => import('./pages/reports/ReportList'));
const ReportDetail = lazy(() => import('./pages/reports/ReportDetail'));

const Loading = () => <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;

const App: React.FC = () => (
  <BrowserRouter>
    <Suspense fallback={<Loading />}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <PrivateRoute>
              <AppLayout />
            </PrivateRoute>
          }
        >
          <Route index element={<Dashboard />} />
          <Route path="datasets" element={<DatasetList />} />
          <Route path="datasets/:id" element={<DatasetDetail />} />
          <Route path="machines" element={<MachineList />} />
          <Route path="machines/:id" element={<MachineDetail />} />
          <Route path="pipelines" element={<PipelineList />} />
          <Route path="pipelines/:id/edit" element={<PipelineEditor />} />
          <Route path="tasks" element={<TaskList />} />
          <Route path="tasks/:id" element={<TaskDetail />} />
          <Route path="reports" element={<ReportList />} />
          <Route path="reports/:id" element={<ReportDetail />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Suspense>
  </BrowserRouter>
);

export default App;
