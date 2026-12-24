'use client'

import { AppLayout } from '@/components/app-layout'
import { RequirePermission } from '@/components/require-permission'
import { UserManagementPage } from '@/components/pages/user-management'

export default function Page() {
  return (
    <AppLayout>
      <RequirePermission action="admin">
        <UserManagementPage />
      </RequirePermission>
    </AppLayout>
  )
}
