import { Suspense } from 'react'
import { AppLayout } from '@/components/app-layout'
import { LoadingState } from '@/components/data-state'
import { RiskMonitoringPage } from '@/components/pages/risk-monitoring'

export default function MonitoringRoute() {
  return (
    <AppLayout>
      <Suspense fallback={<LoadingState />}>
        <RiskMonitoringPage />
      </Suspense>
    </AppLayout>
  )
}
