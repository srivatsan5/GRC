import { Suspense } from 'react'
import { AppLayout } from '@/components/app-layout'
import { LoadingState } from '@/components/data-state'
import { MonitoringactionplanPage } from '@/components/pages/monitoring-action-plan'

export default function Page() {
  return (
    <AppLayout>
      <Suspense fallback={<LoadingState />}>
        <MonitoringactionplanPage />
      </Suspense>
    </AppLayout>
  )
}
