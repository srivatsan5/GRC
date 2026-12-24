'use client'

import { AppLayout } from '@/components/app-layout'
import { RequirePermission } from '@/components/require-permission'
import { SettingsPage } from '@/components/pages/settings'

export default function SettingsRoute() {
  return (
    <AppLayout>
      <RequirePermission action="admin">
        <SettingsPage />
      </RequirePermission>
    </AppLayout>
  )
}
