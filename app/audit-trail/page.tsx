'use client'

import { AppLayout } from '@/components/app-layout'
import { RequirePermission } from '@/components/require-permission'
import { AuditTrailPage } from '@/components/pages/audit-trail'

export default function AuditTrailRoute() {
  return (
    <AppLayout>
      <RequirePermission action="audit">
        <AuditTrailPage />
      </RequirePermission>
    </AppLayout>
  )
}
