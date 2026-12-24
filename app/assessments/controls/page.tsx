import { Suspense } from 'react'
import { AppLayout } from '@/components/app-layout'
import { LoadingState } from '@/components/data-state'
import { AssessmentscontrolsPage } from '@/components/pages/assessments-controls'

export default function Page() {
  return (
    <AppLayout>
      <Suspense fallback={<LoadingState />}>
        <AssessmentscontrolsPage />
      </Suspense>
    </AppLayout>
  )
}
