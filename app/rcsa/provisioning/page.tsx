'use client'

import { AppLayout } from '@/components/app-layout'
import { ProvisioningAllAssessmentsPage } from '@/components/pages/provisioning-all-assessments'

export default function ProvisioningRoute() {
  return (
    <AppLayout>
      <ProvisioningAllAssessmentsPage />
    </AppLayout>
  )
}
