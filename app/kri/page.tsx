'use client'

import { Suspense } from 'react'
import { AppLayout } from '@/components/app-layout'
import { LoadingState } from '@/components/data-state'
import { KriIntelligencePage } from '@/components/pages/kri-intelligence'

export default function Page() {
  return (
    <AppLayout>
      <Suspense fallback={<LoadingState />}>
        <KriIntelligencePage />
      </Suspense>
    </AppLayout>
  )
}
