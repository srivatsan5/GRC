'use client'

import { Suspense } from 'react'
import { AppLayout } from '@/components/app-layout'
import { LoadingState } from '@/components/data-state'
import { WorkflowPage } from '@/components/pages/workflow'

export default function Page() {
  return (
    <AppLayout>
      <Suspense fallback={<LoadingState />}>
        <WorkflowPage />
      </Suspense>
    </AppLayout>
  )
}
